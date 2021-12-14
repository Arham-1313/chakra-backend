from django.contrib import admin

from cms_auth.models import CMSUser, Page, Permission

admin.site.register(CMSUser)
admin.site.register(Page)
admin.site.register(Permission)
