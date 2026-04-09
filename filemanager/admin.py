from django.contrib import admin

from filemanager.models import File, Folder

# Register your models here.


@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    search_fields = ['folder_name']
    autocomplete_fields = ['parent']


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    search_fields = ['file_name']
    autocomplete_fields = ['folder']
