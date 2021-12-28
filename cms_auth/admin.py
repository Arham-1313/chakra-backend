from django.contrib import admin

from cms_auth.models import CMSUser, Permission

admin.site.register(CMSUser)
admin.site.register(Permission)
