from rest_framework import filters, generics
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from chakra_auth.models.user import ChakraUser
from chakra_auth.serializers.users import ChakraUserSerializer, UserPickerSerializer

MIN_SEARCH_LENGTH = 2
MAX_RESULTS = 20
MAX_PAGE_SIZE = 50


class UserSearchPagination(LimitOffsetPagination):
    """Pages are opt-in: without ?limit= the response stays a plain array."""

    default_limit = None
    max_limit = MAX_PAGE_SIZE


class UserListView(generics.ListAPIView):
    """
    Class for searching Chakra Users based on their name or email
    url : '/chakra_auth/search_user/?search={paramter}'
    where the user query is done on {parameter}
    returns : array of users that match the query
    data =[
        {
            id: "value",
            email: "value",
            full_name: "value"
        },
        ...
    ]

    A Chakra admin also gets is_active, is_staff, is_chakra_admin, is_conf_admin,
    username, display_picture and is_josh_user, and may leave the search empty.
    Anyone else needs a search of MIN_SEARCH_LENGTH characters and gets at most
    MAX_RESULTS users.

    With ?limit= (at most MAX_PAGE_SIZE) and ?offset= the response is
    {count, next, previous, results}.
    """

    filter_backends = [filters.SearchFilter]
    search_fields = ['email', 'full_name']
    permission_classes = [IsAuthenticated]
    pagination_class = UserSearchPagination

    def get_serializer_class(self):
        if self.request.user.is_chakra_admin:
            return ChakraUserSerializer
        return UserPickerSerializer

    def get_queryset(self):
        users = ChakraUser.objects.order_by('id')
        search = self.request.query_params.get('search', '').strip()
        if self.request.user.is_chakra_admin or len(search) >= MIN_SEARCH_LENGTH:
            return users
        return users.none()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        if not request.user.is_chakra_admin:
            queryset = queryset[:MAX_RESULTS]
        return Response(self.get_serializer(queryset, many=True).data)
