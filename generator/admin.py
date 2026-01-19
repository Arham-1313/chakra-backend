from django.contrib import admin

from generator.models import (
    EditLog,
    Page,
    XMLPage,
    Template,
    Menu,
    Header,
    Footer,
)


@admin.register(EditLog)
class EditLogAdmin(admin.ModelAdmin):
    autocomplete_fields = ['page', 'user']


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    autocomplete_fields = ['file']
    search_fields = ['file__file_name']


@admin.register(XMLPage)
class XMLPage(admin.ModelAdmin):
    autocomplete_fields = ['file', 'draft_file', 'page']
    search_fields = ['file__file_name', 'draft_file__file_name', 'page']


admin.site.register(Template)


@admin.register(Menu)
class Menu(admin.ModelAdmin):
    autocomplete_fields = ['folder']


@admin.register(Header)
class HeaderAdmin(admin.ModelAdmin):
    autocomplete_fields = ['folder']


@admin.register(Footer)
class FooterAdmin(admin.ModelAdmin):
    autocomplete_fields = ['folder']
    list_display = ['id', 'folder', 'contact_name',
                    'contact_email', 'contact_phone']
    search_fields = ['folder__folder_name', 'contact_name', 'contact_email']
