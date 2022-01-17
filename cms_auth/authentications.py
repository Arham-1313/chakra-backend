from django.contrib.auth.backends import ModelBackend

from cms_auth.models import CMSUser


class CheckUser(ModelBackend):

    def authenticate(self, request, user_json):
        """Authentication Backend for creation or validation of new user from oauth api-view.
        :param user_json: Details of user trying to authenticate
        Returns:
            object: user
        """
        try:
            user = CMSUser.objects.get(id=user_json["userId"])
            user.email=user_json["contactInformation"]["instituteWebmailAddress"]
            display_picture = user_json['person'].get('displayPicture', None)
            if  display_picture != '' and display_picture is not None:
                user.display_picture = 'https://channeli.in' + display_picture
            user.save()
            return user
        except CMSUser.DoesNotExist:
            user = CMSUser.objects.create(
                id=user_json["userId"],
                username=user_json["person"]["fullName"],
                email=user_json["contactInformation"]["instituteWebmailAddress"],
                is_cms_admin=self.check_admin(user_json['person']['roles']),
            )
            display_picture = user_json['person'].get('displayPicture', None)
            if  display_picture != '' and display_picture is not None:
                user.display_picture = 'https://channeli.in' + display_picture
                user.save()
            return user

    def get_user(self, user_id: int):
        return super().get_user(user_id)

    def check_admin(self, roles):
        """Confirms whether cms-admin or not and then specifies role while creating object

        :param roles: roles of the user trying to authenticate
        :return: True if cms-admin, otherwise false
        """
        for item in roles:
            if item['role'] == 'cms-admin':
                return True
        return False
