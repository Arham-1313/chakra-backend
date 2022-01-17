from django.contrib import admin

from chakra_auth.models import ChakraUser, Permission

admin.site.register(ChakraUser)
admin.site.register(Permission)
