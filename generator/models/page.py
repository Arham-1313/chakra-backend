from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.contenttypes.fields import GenericRelation
from django.contrib.contenttypes.models import ContentType
from filemanager.models import File
from chakra_auth.models import Permission
from chakra_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER


class Page(models.Model):
    """
    Pages abstracted into the Page model with the fields 
    essential for regulating permissions on different pages.
    """
    file = models.OneToOneField(
        File, null=True, blank=True, on_delete=models.CASCADE)
    short_url = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        app_label = "generator"

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f"{self.pk}--{self.file.path} | {self.short_url}"

    @property
    def get_folder(self):
        return self.file.folder

    @property
    def path(self):
        return self.file.path


class XMLPage(models.Model):
    """
    This models will store the path to the XML file of
    Page. page be none if the Page is not published.
    """

    title = models.CharField(max_length=255, blank=True, null=True)
    file = models.OneToOneField(
        File, null=True, blank=True, on_delete=models.CASCADE, related_name="xml_page")
    draft_file = models.OneToOneField(
        File, null=True, blank=True, on_delete=models.SET_NULL, related_name="draft_xml_page")
    page = models.OneToOneField(
        Page, on_delete=models.CASCADE, blank=True, null=True, related_name="xml_page")
    page_maintainers = GenericRelation(
        Permission, related_query_name='xml_pages')

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f"{self.pk}: {self.title}"

    @property
    def get_folder(self):
        if self.draft_file:
            return self.draft_file.folder
        elif self.file:
            return self.file.folder

    @property
    def get_node_maintainers_permissions(self):
        folder = self.get_folder
        ct_folder = ContentType.objects.get(model='folder')
        node_maintainers = Permission.objects.none()
        while folder.parent.parent is not None:
            node_maintainers |= Permission.objects.filter(
                content_type=ct_folder, object_id=folder.pk, role=NODE_MAINTAINER)
            folder = folder.parent

        node_maintainers |= Permission.objects.filter(
            content_type=ct_folder, object_id=folder.pk, role=NODE_MAINTAINER)

        return node_maintainers.distinct()

    @property
    def maintainers(self):
        folder = self.get_folder
        ct_folder = ContentType.objects.get(model='folder')
        maintainers = Permission.objects.none()
        while folder.parent.parent is not None:
            maintainers |= Permission.objects.filter(
                content_type=ct_folder, object_id=folder.pk, role=NODE_MAINTAINER)
            folder = folder.parent

        maintainers |= Permission.objects.filter(
            content_type=ct_folder, object_id=folder.pk, role=NODE_MAINTAINER)

        ct_page = ContentType.objects.get(
            model='xmlpage', app_label='generator')
        maintainers |= Permission.objects.filter(
            content_type=ct_page,
            object_id=self.id,
            role=PAGE_MAINTAINER
        )
        return maintainers.distinct()

    def clean(self) -> None:
        super().clean()
        if self.file is None and self.draft_file is None:
            raise ValidationError("Both file and draft_file cannot be None!")

    class Meta:
        app_label = "generator"
