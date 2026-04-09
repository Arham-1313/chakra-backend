"""
Management command: seed_website

Idempotent bootstrap that mirrors generator/scripts/node_gen_util.py but
handles the common situation where directories already exist on disk (or
already have DB rows) without crashing.

Usage:
    python manage.py seed_website
    python manage.py seed_website --test-page    # also creates a minimal XMLPage
"""

import os
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from filemanager.models import File, Folder
from filemanager.utils.file import create_file
from generator.constants import HINDI_FOLDER, HTML_FOLDER, JOSH_USER_FOLDER, XML_FOLDER
from generator.models import Page, XMLPage
from generator.utils.validnodes_config import WEBSITE_NODE_STRUCTURE


def get_or_create_folder(folder_name, parent=None, is_website_uploadable=True):
    """
    get_or_create that is safe whether the directory exists on disk or not.
    Bypasses Folder.clean() (via overide=True) only when the folder already
    exists on-disk so that the directory is not re-created needlessly.
    """
    qs = Folder.objects.filter(folder_name=folder_name, parent=parent)
    if qs.exists():
        return qs.first(), False

    folder = Folder(
        folder_name=folder_name,
        parent=parent,
        is_website_uploadable=is_website_uploadable,
    )
    path = os.path.join(settings.PERSONAL_ROOT, folder.get_path())
    if os.path.exists(path):
        # Directory already on disk – skip clean() so we only create the DB row
        folder.save(overide=True)
    else:
        folder.save()  # will call clean() and os.mkdir via signal
    return folder, True


def ensure_assets(folder):
    assets = Path(settings.PERSONAL_ROOT) / folder.relative_path / 'assets'
    assets.mkdir(parents=True, exist_ok=True)


def create_nodes(node_dict, parent):
    for key, children in node_dict.items():
        node, _ = get_or_create_folder(key, parent=parent)
        ensure_assets(node)
        create_nodes(children, node)


class Command(BaseCommand):
    help = 'Idempotent seed: create root folders, full website node tree, and optionally a test XMLPage.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--test-page',
            action='store_true',
            default=False,
            help='Also create a minimal TestDept/index XMLPage for development testing.',
        )

    def handle(self, *args, **options):
        self.stdout.write('Seeding root folders …')

        html_root, _ = get_or_create_folder(HTML_FOLDER)
        xml_root, _ = get_or_create_folder(XML_FOLDER)
        josh_root, _ = get_or_create_folder(JOSH_USER_FOLDER)

        hindi_xml, _ = get_or_create_folder(HINDI_FOLDER, parent=xml_root)
        hindi_html, _ = get_or_create_folder(HINDI_FOLDER, parent=html_root)

        self.stdout.write(
            f'  HTML={html_root.id}  XML={xml_root.id}  '
            f'JoshUsers={josh_root.id}  '
            f'Hindi/XML={hindi_xml.id}  Hindi/HTML={hindi_html.id}'
        )

        self.stdout.write('Seeding full WEBSITE_NODE_STRUCTURE …')
        for root in (html_root, xml_root, hindi_xml, hindi_html):
            create_nodes(WEBSITE_NODE_STRUCTURE, root)
        self.stdout.write('  Done.')

        if options['test_page']:
            self._create_test_page(xml_root, html_root)

        self.stdout.write(self.style.SUCCESS('seed_website complete.'))

    def _create_test_page(self, xml_root, html_root):
        self.stdout.write('Creating test XMLPage …')

        xml_node, _ = get_or_create_folder('TestDept', parent=xml_root)
        html_node, _ = get_or_create_folder('TestDept', parent=html_root)
        ensure_assets(xml_node)
        ensure_assets(html_node)

        # Static folder required by the app for the HTML node
        get_or_create_folder('TestDept static', parent=html_node, is_website_uploadable=False)

        xml_content = (
            '<HTML>\n'
            '    <Head>\n'
            '    </Head>\n'
            '    <Body>\n'
            '        <TitleBox>\n'
            '            Test Page\n'
            '        </TitleBox>\n'
            '        <FullWidthContainer>\n'
            '            <Description>\n'
            '                Hello from the seeded Test Page.\n'
            '            </Description>\n'
            '        </FullWidthContainer>\n'
            '    </Body>\n'
            '</HTML>\n'
        )
        html_content = (
            '<!doctype html><html><head><title>Test Page</title></head>'
            '<body><h1>Test Page</h1><p>Hello from seeded test page.</p></body></html>\n'
        )

        xml_file = File.objects.filter(folder=xml_node, file_name='index.xml').first()
        if not xml_file:
            xml_file = create_file(xml_node, 'index.xml', override=True)
        Path(xml_file.path).write_text(xml_content)

        html_file = File.objects.filter(folder=html_node, file_name='index.html').first()
        if not html_file:
            html_file = create_file(html_node, 'index.html', override=True)
        Path(html_file.path).write_text(html_content)

        page = Page.objects.filter(file=html_file).first()
        if not page:
            page = Page.objects.create(file=html_file)

        xml_page = XMLPage.objects.filter(file=xml_file).first()
        if not xml_page:
            xml_page = XMLPage.objects.create(title='Test Page', file=xml_file, page=page)
        else:
            changed = False
            if not xml_page.page:
                xml_page.page = page
                changed = True
            if not xml_page.title:
                xml_page.title = 'Test Page'
                changed = True
            if changed:
                xml_page.save()

        # Create a minimal Menu on the XML node so preview doesn't crash with
        # "'NoneType' object has no attribute 'menu'"
        from generator.models import Menu

        empty_menu_json = '[]'
        menu_obj, menu_created = Menu.objects.get_or_create(
            folder=xml_node,
            defaults={'menu': empty_menu_json},
        )
        if not menu_created and not menu_obj.menu:
            menu_obj.menu = empty_menu_json
            menu_obj.save()

        self.stdout.write(
            f"  XMLPage id={xml_page.id}  title='{xml_page.title}'\n"
            f'  XML  file: {xml_file.relative_path}\n'
            f'  HTML file: {html_file.relative_path}\n'
            f'  Menu id={menu_obj.id}  folder={menu_obj.folder.folder_name}'
        )
