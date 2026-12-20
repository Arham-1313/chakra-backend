from rest_framework import status
from rest_framework.test import APITestCase

from chakra_auth.models import ChakraUser
from chakra_auth.views.usersearch import MAX_PAGE_SIZE, MAX_RESULTS

URL = '/chakra_auth/search_user/'
PICKER_FIELDS = {'id', 'full_name', 'email'}
ADMIN_FIELDS = PICKER_FIELDS | {
    'is_active',
    'is_staff',
    'is_chakra_admin',
    'is_conf_admin',
    'username',
    'display_picture',
    'is_josh_user',
}


def make_user(username, full_name, **extra):
    return ChakraUser.objects.create(username=username, email=f'{username}@example.ac.in', full_name=full_name, **extra)


class UserSearchTestCase(APITestCase):
    def setUp(self):
        self.user = make_user('editor', 'Page Editor')
        self.admin = make_user('admin', 'Site Admin', is_chakra_admin=True)
        self.asha = make_user('asha.rao', 'Asha Rao')
        self.ashok = make_user('ak', 'Ashok Kumar')
        self.meera = make_user('meera', 'Meera Nair', is_conf_admin=True)

    def names(self, response):
        return sorted(person['full_name'] for person in response.data)


class AnonymousUserSearchTests(UserSearchTestCase):
    def test_request_without_login_is_refused(self):
        response = self.client.get(URL, {'search': 'asha'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class NormalUserSearchTests(UserSearchTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_authenticate(user=self.user)

    def test_no_search_term_gives_an_empty_list(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_short_search_term_gives_an_empty_list(self):
        for term in ('', 'a', ' a ', '  '):
            with self.subTest(term=term):
                self.assertEqual(self.client.get(URL, {'search': term}).data, [])

    def test_search_matches_the_name(self):
        response = self.client.get(URL, {'search': 'ash'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.names(response), ['Asha Rao', 'Ashok Kumar'])

    def test_search_matches_the_email(self):
        response = self.client.get(URL, {'search': 'asha.rao@'})
        self.assertEqual(self.names(response), ['Asha Rao'])

    def test_result_has_only_the_picker_fields(self):
        response = self.client.get(URL, {'search': 'meera'})
        self.assertEqual(len(response.data), 1)
        self.assertEqual(set(response.data[0]), PICKER_FIELDS)
        self.assertEqual(
            dict(response.data[0]),
            {'id': self.meera.id, 'full_name': 'Meera Nair', 'email': 'meera@example.ac.in'},
        )

    def test_result_count_is_capped(self):
        for number in range(MAX_RESULTS + 5):
            make_user(f'member{number}', f'Member {number}')
        response = self.client.get(URL, {'search': 'member'})
        self.assertEqual(len(response.data), MAX_RESULTS)

    def test_limit_gives_a_page(self):
        response = self.client.get(URL, {'search': 'ash', 'limit': 1})
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(set(response.data['results'][0]), PICKER_FIELDS)

    def test_limit_does_not_lift_the_search_term_rule(self):
        response = self.client.get(URL, {'limit': 50})
        self.assertEqual(response.data['count'], 0)
        self.assertEqual(response.data['results'], [])

    def test_page_size_is_capped(self):
        for number in range(MAX_PAGE_SIZE + 5):
            make_user(f'member{number}', f'Member {number}')
        response = self.client.get(URL, {'search': 'member', 'limit': MAX_PAGE_SIZE * 10})
        self.assertEqual(response.data['count'], MAX_PAGE_SIZE + 5)
        self.assertEqual(len(response.data['results']), MAX_PAGE_SIZE)


class AdminUserSearchTests(UserSearchTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_authenticate(user=self.admin)

    def test_no_search_term_lists_every_user(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), ChakraUser.objects.count())

    def test_result_keeps_the_role_fields(self):
        response = self.client.get(URL, {'search': 'meera'})
        self.assertEqual(set(response.data[0]), ADMIN_FIELDS)
        self.assertTrue(response.data[0]['is_conf_admin'])

    def test_search_filters_the_list(self):
        response = self.client.get(URL, {'search': 'ash'})
        self.assertEqual(self.names(response), ['Asha Rao', 'Ashok Kumar'])

    def test_limit_and_offset_give_pages_in_a_stable_order(self):
        first = self.client.get(URL, {'limit': 2})
        second = self.client.get(URL, {'limit': 2, 'offset': 2})
        self.assertEqual(first.data['count'], 5)
        ids = [person['id'] for person in first.data['results'] + second.data['results']]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(set(ids)), 4)
