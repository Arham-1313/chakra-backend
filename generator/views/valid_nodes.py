from cms_auth.constants import NODE_MAINTAINER
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from generator.utils.validnodes_config import VALID_CHILDREN
from generator.models import XMLPage
from filemanager.models import Folder
from django.contrib.contenttypes.models import ContentType
import json


class ValidNodesApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get_folders(self, parent, subfolders: set):

        subfolders.add(parent.folder_name)

        for folder in parent.folders.all():
            subfolders.add(folder.folder_name)
            print(subfolders)

            for child in folder.folders.all():
                print(child.folder_name)
                self.get_folders(child, subfolders)

    def get(self, request):
        """
        Returns the available Parent Nodes corresponding to a special node.
        Returns empty corresponding to a special node if the user is not a
        NODE MAINTAINER in any of the parent nodes lying within it.

        {
            special_node1: [parent_node1, parent_node2 ...],
            special_node2: [parent_node1, parent_node2 ...],
            .
            .
            special_nodeN: [parent_node1, parent_node2 ...]
        }
        """
        usr_prms = request.user.user_perms.all()
        resp_dict = {k: set() for k in VALID_CHILDREN.keys()}
        ctype = ContentType.objects.get(model='folder')
        user_special_nodes = set()
        for perm in usr_prms:
            if perm.content_type == ctype:
                if perm.role == NODE_MAINTAINER:
                    curr = perm.folders.all()[0]
                    parent_subfolders = set()

                    while curr.parent.parent is not None:
                        curr = curr.parent
                    user_special_nodes.add(curr)

                    self.get_folders(perm.folders.all()[0], parent_subfolders)
                    print(parent_subfolders)

                    for item in iter(parent_subfolders):
                        resp_dict[curr.folder_name].add(item)

        final_dict = {}
        for item in iter(user_special_nodes):
            final_dict[item.folder_name] = resp_dict[item.folder_name]

        return Response(final_dict, status.HTTP_200_OK)
