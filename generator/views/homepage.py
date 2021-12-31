from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from generator.utils.validnodes_config import VALID_CHILDREN
from cms_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from django.db.models import Q
from generator.models import Page, XMLPage
from cms_auth.models import Permission
from rest_framework import status
import json
import copy


class HomePageView(APIView):

    permission_classes = [IsAuthenticated]
    valid_roles = [NODE_MAINTAINER, PAGE_MAINTAINER]
    MAX_FOLDER_DEPTH = 10

    def add_key(self, elements: list, value: list):
        """
        Dynamically create nested dictionary with the specified folder_name array
        """
        result = {}
        if len(elements) > 1:
            result[elements[0]] = self.add_key(elements[1:], value[1:])
            result['folder_name'] = value[0]
            result['childNode'] = []
        else:
            result[elements[0]] = value[0]
            result['childNode'] = []
        return result

    def search(self, dt: dict, val: list, file):
        """
        Search for a nested level to append childNode, returns False if no such nested structure exists
        """
        cnt = 0
        mydt = dt
        if len(dt.keys()) == 0:
            return False
        while isinstance(mydt, dict):

            if mydt.get('folder_name') is not None:
                if mydt['folder_name'] != val[cnt]:
                    return False
            elif mydt['parentNode'] != val[cnt]:
                return False
            cnt += 1
            if cnt >= len(val):
                mydt['childNode'].append(file)
                break
            mydt = mydt['parentNode']

        return cnt >= len(val)
# Not Working as expected

    def searchChildNode(self, lt: list, val: list, file):
        for mydict in lt:
            if self.search(mydict, val[:: -1], file):
                return True
        return False

    def get(self, request):
        """
        Send all the accessible xml/html pages to the node/page MAINTAINER
        Every xmlpage is sent as:
        sp1:{
            nodes:[
                {
                    parentNode:{
                        parentNode :{
                            .
                            .
                            {
                                parentNode: <folder-name>
                                children = []
                            }
                        }
                    }
                    name: <folder-name>
                    children = []
                },

            ],
            leaf:[
                {
                    page: <file>,
                    status : <status>
                    id : <id>
                },

            ]
        }

        """
        xmlpages = XMLPage.objects.all()
        user_xml_pages = []
        resp_dict = {k: {} for k in VALID_CHILDREN.keys()}

        for key in VALID_CHILDREN.keys():
            # for i in range(1, self.MAX_FOLDER_DEPTH):
            #     resp_dict[key][i] = list()
            resp_dict[key]['spLeafNode'] = list()
            resp_dict[key]['nodes'] = list()

        for xml_page in xmlpages:
            for perm in xml_page.page_maintainers.all():
                if perm.user == request.user:
                    user_xml_pages.append(xml_page)
                    break

        for xmlpage in user_xml_pages:
            f = xmlpage.draft_file if xmlpage.draft_file is not None else xmlpage.file
            folder = f.folder
            file_dict = {
                "page": f.file_name,
                "status": "draft" if xmlpage.page is None else "publish",
                "id": xmlpage.id
            }
            cnt = 0
            val = []
            while folder.parent.parent is not None:
                val.append(folder.folder_name)
                folder = folder.parent
                cnt += 1
            sp_name = folder.folder_name
            print(sp_name)
            if len(val) == 0:
                resp_dict[sp_name]['spLeafNode'].append(file_dict)

            else:
                exists = False
                if self.searchChildNode(resp_dict[sp_name]['nodes'], val, file_dict):
                    exists = True

                if not exists:
                    resp_dict[sp_name]['nodes'].append(self.add_key(
                        ['parentNode' for x in range(cnt)], val[::-1]))
                    self.searchChildNode(
                        resp_dict[sp_name]['nodes'], val, file_dict)
        return Response(resp_dict, status.HTTP_200_OK)
