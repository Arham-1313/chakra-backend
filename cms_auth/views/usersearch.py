from rest_framework import filters
from cms_auth.models.user import CMSUser
from rest_framework import generics
from cms_auth.serializers.users import CMSUserSerializer
from rest_framework.permissions import IsAuthenticated

class UserListView(generics.ListAPIView):
    """
    Class for searching CMS Users based on their username
    url : '/cms_auth/search_user/?search={paramter}'
    where the user query is done on {parameter}
    returns : array of users that match the query
    data =[
        {
            id: "value",
            is_active: "value",
            is_cms_admin: "value",
            is_conf_admin: "value,
            is_staff: "value",
            username: "value",
            display_picture: "value"
        },
        ...
    ]
    """
    
    queryset = CMSUser.objects.all()
    serializer_class = CMSUserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['username']
    permission_classes = [IsAuthenticated]
