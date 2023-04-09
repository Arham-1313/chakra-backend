from urllib.parse import urlparse

from django.apps import apps
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from chakra_backend.settings import IITR_BASE_WEBSITE
from confman.models import Shorturl
from confman.models import Subdomain
from confman.serializers.subdomain import SubdomainRetrieveSerializer
from confman.constants import APPROVED_STATUS, FACULTY_SHORT_URL, IITR_SHORTNAME, FOLDER_SHORT_URL, PENDING_STATUS
from generator.constants import XML_FOLDER

Folder = apps.get_model('filemanager', 'Folder')
XMLPage = apps.get_model('generator', 'XMLPage')
Subdomain = apps.get_model('confman', 'Subdomain')


class ShortUrlRetrieveSerializer(ModelSerializer):
    user_name = serializers.CharField(
        source='requesting_person.full_name', read_only=True)
    user_email = serializers.EmailField(
        source='requesting_person.email', read_only=True)
    object_id = serializers.IntegerField()  # shouldn't it be an XMLPage
    url_type = serializers.CharField()
    subdomains = SubdomainRetrieveSerializer(many=True)
    url = serializers.SerializerMethodField()
    all_urls = serializers.SerializerMethodField()
    site_link = serializers.SerializerMethodField()

    class Meta:
        model = Shorturl
        fields = ['id', 'user_name', 'user_email',
                  'shorturl', 'url_type', 'subdomains', 'object_id', 'approval_status', 'url', 'site_link','rejection_reason','request_from','all_urls']

    def get_url(self, obj):
        return obj.url
    
    def get_all_urls(self, obj):
        return obj.all_urls

    def get_site_link(self, obj):
        #TODO: Update for folder shorturl requests
        if(obj.url_type == FACULTY_SHORT_URL):
            try:
                xml_page = XMLPage.objects.get(id=obj.object_id)
            except (XMLPage.DoesNotExist, Folder.DoesNotExist) as _:
                raise ValidationError({"error": "Invalid Object Id"})

            if(xml_page.file):
                path = xml_page.page.file.relative_path
                pathArr = path.split("/")[1:] 
                path = "/".join(pathArr)
                return f"{IITR_BASE_WEBSITE}/{path}"

        return ''

class ShortUrlCreateOrUpdateSerializer(ModelSerializer):
    requesting_person = serializers.HiddenField(
        default=serializers.CurrentUserDefault())
    approval_status = serializers.HiddenField(default=PENDING_STATUS)
    object_id = serializers.IntegerField()
    # subdomains is a many to many field, handle this as a queryset in viewset

    class Meta:
        model = Shorturl
        fields = ['shorturl',  'url_type', 'approval_status',
                  'requesting_person', 'subdomains', 'object_id','request_from','rejection_reason']

    def validate(self, attrs):
        data = super().validate(attrs)
        object_id = data.get('object_id')
        url_type = data.get('url_type')
        shorturlInstance = self.instance

        try:
            if url_type == FOLDER_SHORT_URL:
                obj = Folder.objects.get(id=object_id)
            else:
                obj = XMLPage.objects.get(id=object_id)
        except (XMLPage.DoesNotExist, Folder.DoesNotExist) as _:
            raise ValidationError({"error": "Invalid Object Id"})
        if url_type == FACULTY_SHORT_URL and obj.page is None:
            raise ValidationError(
                {"error": "Requested page not published yet"})
        subdomains = data.pop('subdomains')

        for sd in subdomains:
            if sd.approval_status != APPROVED_STATUS:
                raise ValidationError(
                    {"error": "Requested subdomain needs to be approved by a conf-admin"})
            if url_type == FOLDER_SHORT_URL and sd.folder != obj:
                raise ValidationError(
                    {"error": f"You cannot request short url for {sd.subdomain}"})
            if url_type == FACULTY_SHORT_URL and not obj.check_ancestor_folder(sd.folder):
                raise ValidationError(
                    {"error": f"Requested subdomain {sd.subdomain} does not contain {obj.title}"})
        content_obj = shorturlInstance and shorturlInstance.content_object
        if content_obj and content_obj != obj:
            raise ValidationError(
                {"error": f"You should create a new request instead for {obj}"})

        xml_folder = Folder.objects.get(
            folder_name=XML_FOLDER, parent=None)
        iitr_base_domain = Subdomain.objects.get(
            folder=xml_folder, shortname=IITR_SHORTNAME)
        subdomains.append(iitr_base_domain)
        subdomains = list(set(subdomains))
        data['subdomains'] = subdomains
        data['content_object'] = obj
        shorturl = data.get('shorturl')
        if shorturl and shorturlInstance and shorturl == shorturlInstance.shorturl:
            data['approval_status'] = shorturlInstance.approval_status
        return data
