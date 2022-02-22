import json

from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from filemanager.models import Folder
from chakra_auth.models import Permission
from chakra_auth.constants import NODE_MAINTAINER
from generator.models import XMLPage, Menu
from generator.serializers.menu import MenuDetailSerializer, MenuListSerializer
from generator.permissions import MenuPermission


class MenuViewSet(ModelViewSet):
    serializer_class = MenuDetailSerializer
    permission_classes = (MenuPermission,)
    queryset = Menu.objects.all()
    http_method_names = ['get', 'put']

    def retrieve(self, request, pk):
        if pk is None:
            return Response("Menu Id not given", status=status.HTTP_400_BAD_REQUEST)
        try:
            menu = Menu.objects.get(id=pk)
        except Menu.DoesNotExist:
            return Response("Menu does not exist", status=status.HTTP_404_NOT_FOUND)

        data = MenuDetailSerializer(menu).data
        data['menu'] = json.loads(data['menu'])

        return Response(data=data, status=status.HTTP_200_OK)

    def update(self, request, pk):
        menu = request.data.get('menu', None)
        if menu is None:
            return Response("Menu not given", status=status.HTTP_400_BAD_REQUEST)

        menu = json.dumps(menu)
        serializer = MenuDetailSerializer(
            data={'menu': menu}, instance=Menu.objects.get(id=pk))
        serializer.is_valid(raise_exception=True)
        menu_updated = serializer.save()
        response = {
            "id": menu_updated.id,
            "menu": json.loads(menu_updated.menu)
        }
        return Response(response, status=status.HTTP_200_OK)

    def list(self, request):
        """
        List API to return the List of Menus accessible
        to the User.
        :param: request - Request to be server
        :return: List of Menus
        """
        user = request.user
        ct_folder = ContentType.objects.get(model='folder')
        folder_permissions = Permission.objects.filter(
            Q(user=user) & Q(content_type=ct_folder) & Q(role=NODE_MAINTAINER))
        if user.is_chakra_admin:
            menus = Menu.objects.all()
        else:
            menus = Menu.objects.filter(
                folder__id__in=folder_permissions.values_list('object_id', flat=True))
        return Response(MenuListSerializer(menus, many=True).data, status=status.HTTP_200_OK)

    def get_menu_for_folder(self, folder_id):
        try:
            folder = Folder.objects.get(id=folder_id)
        except Folder.DoesNotExist:
            return None

        menu = Folder.objects.none
        while True:
            if folder is None:
                return None
            menu = Menu.objects.filter(folder=folder)
            if menu.exists():
                break
            folder = folder.parent
        return menu.get()

    @action(detail=False, methods=['get'], url_path='core', url_name='core', permission_classes=[AllowAny])
    def get_menu(self, request):
        """
        parameter : /generator/menu/core/?xml_page={xml_page_id}
        Returns menu corresponding to given xml_page
        {
          "menu": {
                  "Fixed_Nodes 1": {
                      "link": "www.google.com/apple"
                  },
                  "Fixed Nodes 2": {
                      "link": "www.google.com",
                      "Sub Menu 1": {
                          "link": "something",
                          "Nested Menu ": {
                              "link": "apple.com"
                          }
                      }
                  }
              }
        }
        """
        xml_page_id = request.GET.get('xml_page', None)
        if xml_page_id is None:
            return Response({"msg": "Missing parameter xml Page ID"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            xml_obj = XMLPage.objects.get(id=int(xml_page_id))
        except XMLPage.DoesNotExist:
            return Response({"msg": "XML Page Does Not Exist"}, status=status.HTTP_404_NOT_FOUND)

        parent_folder = xml_obj.get_folder

        menu = self.get_menu_for_folder(parent_folder.id)
        if menu is None:
            return Response({"msg": "Menu not found"}, status=status.HTTP_404_NOT_FOUND)
        data = MenuDetailSerializer(menu).data
        menu = json.loads(data['menu'])
        menu_list = []
        for key, value in menu.items():
            menu_list.append({key: value})
        data['menu'] = json.dumps(menu_list)
        return Response(data, status=status.HTTP_200_OK)
