from django.contrib import admin

from chakra_auth.models import ChakraUser, Permission


@admin.register(ChakraUser)
class ChakraUserAdmin(admin.ModelAdmin):
    search_fields = ['full_name']


admin.site.register(Permission)
