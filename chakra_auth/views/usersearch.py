from rest_framework import filters
from chakra_auth.models.user import ChakraUser
from rest_framework import generics
from chakra_auth.serializers.users import ChakraUserSerializer
from rest_framework.permissions import IsAuthenticated

class UserListView(generics.ListAPIView):
    """
    Class for searching Chakra Users based on their username
    url : '/chakra_auth/search_user/?search={paramter}'
    where the user query is done on {parameter}
    returns : array of users that match the query
    data =[
        {
            id: "value",
            is_active: "value",
            is_chakra_admin: "value",
            is_conf_admin: "value,
            is_staff: "value",
            username: "value",
            display_picture: "value",
            email: "value",
            full_name: "value"
        },
        ...
    ]
    """
    
    queryset = ChakraUser.objects.all()
    serializer_class = ChakraUserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['email', 'full_name']
    permission_classes = [IsAuthenticated]
