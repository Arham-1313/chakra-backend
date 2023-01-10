from django.contrib import admin

from confman.models import *


@admin.register(Subdomain)
class SubdomainAdmin(admin.ModelAdmin):
    autocomplete_fields = ['folder', 'homepage']
    search_fields = ['folder__folder_name', 'homepage__title']


@admin.register(Shorturl)
class ShorturlAdmin(admin.ModelAdmin):
    autocomplete_fields = ['subdomains']
    search_fields = ['shorturl', 'subdomains__folder__folder_name', 'approval_status']
