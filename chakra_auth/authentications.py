from django.contrib.auth.backends import ModelBackend

from chakra_auth.models import ChakraUser


class CheckUser(ModelBackend):
    def authenticate(self, request, user_json):
        """Authentication Backend for creation or validation of new user from oauth api-view.
        :param user_json: Details of user trying to authenticate
        Returns:
            object: user
        """
        try:
            user = ChakraUser.objects.get(id=user_json['userId'])
            user.email = user_json['contactInformation']['instituteWebmailAddress']
            display_picture = user_json['person'].get('displayPicture', None)
            if display_picture != '' and display_picture is not None:
                user.display_picture = 'https://channeli.in' + display_picture
            user.save()
            return user
        except ChakraUser.DoesNotExist:
            user = ChakraUser(
                id=user_json['userId'],
                username=f'{(user_json["person"]["fullName"]).replace(" ", "_")}_{user_json["userId"]}',
                full_name=user_json['person']['fullName'],
                email=user_json['contactInformation']['instituteWebmailAddress'],
                is_chakra_admin=self.check_admin(user_json['person']['roles']),
            )
            # These accounts sign in through OAuth only.
            user.set_unusable_password()
            display_picture = user_json['person'].get('displayPicture', None)
            if display_picture != '' and display_picture is not None:
                user.display_picture = 'https://channeli.in' + display_picture
            user.save()
            return user

    def get_user(self, user_id: int):
        return super().get_user(user_id)

    def check_admin(self, roles):
        """Confirms whether chakra-admin or not and then specifies role while creating object

        :param roles: roles of the user trying to authenticate
        :return: True if chakra-admin, otherwise false
        """
        for item in roles:
            if item['role'] == 'chakra-admin':
                return True
        return False
