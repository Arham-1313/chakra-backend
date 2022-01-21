from django.contrib import admin

from generator.models import EditLog, Page, XMLPage, Template

admin.site.register(EditLog)
admin.site.register(Page)
admin.site.register(XMLPage)
admin.site.register(Template)