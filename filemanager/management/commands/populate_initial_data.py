"""
Django management command to populate initial data for Chakra CMS.

This command initializes the required folder structure, menu data, and permissions.

Usage:
    python manage.py populate_initial_data
    python manage.py populate_initial_data --reset  (clear and reinitialize)
"""

import os

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db.models.signals import post_save, pre_delete

from chakra_auth.constants import JOSH_USER
from chakra_auth.models import ChakraUser, Permission
from filemanager.models import Folder
from filemanager.models.folder import create_josh_config, make_empty_folder, remove_folder


class Command(BaseCommand):
    help = 'Populate initial folder structure, menu data, and permissions for Chakra CMS'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset all folders and reinitialize (dangerous - use with caution)',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n' + '=' * 70))
        self.stdout.write(self.style.SUCCESS('Chakra CMS - Initial Data Population'))
        self.stdout.write(self.style.SUCCESS('=' * 70 + '\n'))

        # Reset if requested
        if options.get('reset'):
            self._reset_data()

        # Disable signals to avoid permission errors during initial population
        self._disable_signals()

        try:
            # Step 1: Create root folders
            self.stdout.write(self.style.HTTP_INFO('\n📁 Step 1: Creating root folders...'))
            self._create_root_folders()

            # Step 2: Create test folders
            self.stdout.write(self.style.HTTP_INFO('\n📁 Step 2: Creating test folders...'))
            self._create_test_folders()

            # Step 3: Create HTML and other required folders
            self.stdout.write(self.style.HTTP_INFO('\n📁 Step 3: Creating system folders...'))
            self._create_system_folders()

            # Step 4: Generate josh configuration
            self.stdout.write(self.style.HTTP_INFO('\n⚙️  Step 4: Generating josh configuration...'))
            self._generate_josh_config()

            # Step 5: Setup permissions for folders
            self.stdout.write(self.style.HTTP_INFO('\n🔐 Step 5: Setting up folder permissions...'))
            self._setup_permissions()

            # Step 6: Populate menu data
            self.stdout.write(self.style.HTTP_INFO('\n📋 Step 6: Populating menu data...'))
            self._populate_menu_data()

            self.stdout.write(self.style.SUCCESS('\n' + '=' * 70))
            self.stdout.write(self.style.SUCCESS('✅ INITIALIZATION COMPLETE'))
            self.stdout.write(self.style.SUCCESS('=' * 70 + '\n'))

            # Print summary
            self._print_summary()

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ ERROR: {str(e)}'))
            raise CommandError(f'Failed to populate initial data: {str(e)}')

        finally:
            # Re-enable signals
            self._enable_signals()

    def _disable_signals(self):
        """Temporarily disable Django signals to avoid permission errors."""
        self.stdout.write('   Disabling signals...')
        post_save.disconnect(make_empty_folder, sender=Folder)
        post_save.disconnect(create_josh_config, sender=Folder)
        pre_delete.disconnect(remove_folder, sender=Folder)

    def _enable_signals(self):
        """Re-enable Django signals."""
        self.stdout.write('   Re-enabling signals...')
        post_save.connect(make_empty_folder, sender=Folder)
        post_save.connect(create_josh_config, sender=Folder)
        pre_delete.connect(remove_folder, sender=Folder)

    def _reset_data(self):
        """Reset all folder data (use with caution)."""
        self.stdout.write(self.style.WARNING('\n⚠️  RESET MODE - Clearing all folders...'))

        count = Folder.objects.count()
        Folder.objects.all().delete()

        self.stdout.write(self.style.SUCCESS(f'   ✓ Deleted {count} folders'))

    def _create_root_folders(self):
        """Create required root folders."""
        root_folders = [
            'JoshUsers',
            'HTML',
            'XML',
        ]

        for folder_name in root_folders:
            try:
                folder = Folder.objects.get(parent=None, folder_name=folder_name)
                self.stdout.write(f'   ✓ {folder_name} (ID: {folder.id}) - already exists')
            except Folder.DoesNotExist:
                # Ensure filesystem directory exists
                folder_path = os.path.join(settings.PERSONAL_ROOT, folder_name)
                os.makedirs(folder_path, exist_ok=True)

                try:
                    folder = Folder.objects.create(folder_name=folder_name, parent=None)
                    self.stdout.write(self.style.SUCCESS(f'   ✓ Created {folder_name} (ID: {folder.id})'))
                except Exception as e:
                    # If folder exists on filesystem but not in DB, create it with override
                    if 'same name already exists' in str(e):
                        folder = Folder(folder_name=folder_name, parent=None)
                        folder.save(overide=True)
                        self.stdout.write(
                            self.style.SUCCESS(f'   ✓ Created {folder_name} (ID: {folder.id}) - with override')
                        )
                    else:
                        raise

    def _create_test_folders(self):
        """Create test folders under JoshUsers."""
        try:
            josh_users = Folder.objects.get(folder_name='JoshUsers', parent=None)
        except Folder.DoesNotExist:
            raise CommandError('JoshUsers root folder not found. Run without --reset first.')

        test_folders = [
            'TestUser1',
            'TestUser2',
            'TestData',
            'SampleContent',
        ]

        for folder_name in test_folders:
            try:
                folder = Folder.objects.get(parent=josh_users, folder_name=folder_name)
                self.stdout.write(f'   ✓ {folder_name} - already exists')
            except Folder.DoesNotExist:
                # Ensure filesystem directory exists
                folder_path = os.path.join(settings.PERSONAL_ROOT, 'JoshUsers', folder_name)
                os.makedirs(folder_path, exist_ok=True)

                try:
                    folder = Folder.objects.create(folder_name=folder_name, parent=josh_users)
                    self.stdout.write(self.style.SUCCESS(f'   ✓ Created {folder_name}'))
                except Exception as e:
                    if 'same name already exists' in str(e):
                        folder = Folder(folder_name=folder_name, parent=josh_users)
                        folder.save(overide=True)
                        self.stdout.write(self.style.SUCCESS(f'   ✓ Created {folder_name} (with override)'))
                    else:
                        raise

    def _create_system_folders(self):
        """Create system-level folders."""
        system_folders = [
            ('HTML', ['Pages', 'Components', 'Templates']),
            ('XML', ['Schemas', 'Config']),
        ]

        for root_name, subfolders in system_folders:
            try:
                root = Folder.objects.get(folder_name=root_name, parent=None)

                for subfolder_name in subfolders:
                    try:
                        subfolder = Folder.objects.get(parent=root, folder_name=subfolder_name)
                        self.stdout.write(f'   ✓ {root_name}/{subfolder_name} - already exists')
                    except Folder.DoesNotExist:
                        # Ensure filesystem directory exists
                        folder_path = os.path.join(settings.PERSONAL_ROOT, root_name, subfolder_name)
                        os.makedirs(folder_path, exist_ok=True)

                        try:
                            subfolder = Folder.objects.create(folder_name=subfolder_name, parent=root)
                            self.stdout.write(self.style.SUCCESS(f'   ✓ Created {root_name}/{subfolder_name}'))
                        except Exception as e:
                            if 'same name already exists' in str(e):
                                subfolder = Folder(folder_name=subfolder_name, parent=root)
                                subfolder.save(overide=True)
                                self.stdout.write(
                                    self.style.SUCCESS(f'   ✓ Created {root_name}/{subfolder_name} (with override)')
                                )
                            else:
                                raise
            except Folder.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'   ⚠️  {root_name} root folder not found, skipping subfolders'))

    def _generate_josh_config(self):
        """Generate josh-route.conf configuration file for all JoshUsers folders."""
        try:
            from string import Template

            try:
                from confman.config import JOSHURL_TEMPLATE, SHORT_URL_DIR
            except ModuleNotFoundError:
                from confman.config_defaults import JOSHURL_TEMPLATE, SHORT_URL_DIR
            from generator.constants import JOSH_USER_FOLDER

            # Create directory
            os.makedirs(SHORT_URL_DIR, exist_ok=True)

            # Get JoshUsers folder
            try:
                josh_folder = Folder.objects.get(parent=None, folder_name=JOSH_USER_FOLDER)
            except Folder.DoesNotExist:
                self.stdout.write(self.style.WARNING('   ⚠️  JoshUsers folder not found, skipping josh config'))
                return

            # Resolve template path (handles both relative and absolute paths)
            template_path = os.path.join(settings.BASE_DIR, JOSHURL_TEMPLATE)
            if not os.path.exists(template_path):
                self.stdout.write(self.style.WARNING(f'   ⚠️  Template not found: {template_path}'))
                return

            # Read template
            with open(template_path, 'r') as f:
                template_text = f.read()

            # Generate configuration
            t = Template(template=template_text)
            configuration = ''
            folders = Folder.objects.filter(parent=josh_folder)

            for folder in folders:
                configuration += t.substitute(folder_name=folder.folder_name)

            # Write config
            short_url_conf = os.path.join(SHORT_URL_DIR, 'josh-route.conf')
            with open(short_url_conf, 'w') as f:
                f.write(configuration)

            self.stdout.write(self.style.SUCCESS(f'   ✓ Generated josh-route.conf with {len(folders)} folders'))

        except Exception as e:
            self.stdout.write(self.style.WARNING(f'   ⚠️  Could not generate josh config: {str(e)}'))

    def _setup_permissions(self):
        """Setup permissions for root folders so they appear in frontend."""
        try:
            # Get all admin users (ChakraUser with superuser status)
            admin_users = ChakraUser.objects.filter(is_superuser=True)

            if not admin_users.exists():
                self.stdout.write(self.style.WARNING('   ⚠️  No admin users found, skipping permissions'))
                return

            # Get root folders that need permissions
            folders_needing_perms = {
                'HTML': JOSH_USER,
                'JoshUsers': JOSH_USER,
            }

            perm_count = 0
            for folder_name, role in folders_needing_perms.items():
                try:
                    folder = Folder.objects.get(parent=None, folder_name=folder_name)
                except Folder.DoesNotExist:
                    self.stdout.write(f'   ⚠️  {folder_name} folder not found')
                    continue

                # Create permissions for each admin user
                for admin_user in admin_users:
                    # Check if permission already exists
                    perm_exists = Permission.objects.filter(
                        user=admin_user, role=role, content_type__model='folder', object_id=folder.id
                    ).exists()

                    if perm_exists:
                        self.stdout.write(f'   ✓ {folder_name} - permission already exists for {admin_user.username}')
                    else:
                        # Create new permission using GenericForeignKey
                        Permission.objects.create(user=admin_user, role=role, content_object=folder)
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'   ✓ Created {folder_name} permission for {admin_user.username} ({role})'
                            )
                        )
                        perm_count += 1

            if perm_count > 0:
                self.stdout.write(self.style.SUCCESS(f'   ✓ Total permissions created: {perm_count}'))

        except Exception as e:
            self.stdout.write(self.style.WARNING(f'   ⚠️  Could not setup permissions: {str(e)}'))

    def _populate_menu_data(self):
        """Populate default menu and configuration data."""
        try:
            # Try to import menu model if it exists
            from website.models import Menu

            default_menus = [
                {
                    'name': 'Main Navigation',
                    'slug': 'main-navigation',
                    'description': 'Primary navigation menu',
                },
                {
                    'name': 'Footer Links',
                    'slug': 'footer-links',
                    'description': 'Footer navigation menu',
                },
                {
                    'name': 'Sidebar Menu',
                    'slug': 'sidebar-menu',
                    'description': 'Sidebar navigation menu',
                },
            ]

            created_count = 0
            for menu_data in default_menus:
                menu, created = Menu.objects.get_or_create(
                    slug=menu_data['slug'],
                    defaults={
                        'name': menu_data['name'],
                        'description': menu_data['description'],
                    },
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'   ✓ Created menu: {menu.name}'))
                    created_count += 1
                else:
                    self.stdout.write(f'   ✓ Menu "{menu.name}" already exists')

            if created_count == 0:
                self.stdout.write('   ✓ All menus already exist')

        except ImportError:
            self.stdout.write(self.style.WARNING('   ⚠️  Website menu model not found, skipping'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'   ⚠️  Could not populate menus: {str(e)}'))

    def _print_summary(self):
        """Print a summary of created data."""
        total_folders = Folder.objects.count()
        root_folders = Folder.objects.filter(parent=None).count()

        self.stdout.write(self.style.SUCCESS('\n📊 DATA SUMMARY:'))
        self.stdout.write('-' * 70)
        self.stdout.write('\n   📁 Folders:')
        self.stdout.write(f'      Total: {total_folders}')
        self.stdout.write(f'      Root: {root_folders}')

        self.stdout.write('\n   📂 Folder Hierarchy:')

        for root in Folder.objects.filter(parent=None).order_by('folder_name'):
            subfolders = Folder.objects.filter(parent=root).count()
            self.stdout.write(f'      ├─ {root.folder_name} ({subfolders} subfolders)')

            for subfolder in Folder.objects.filter(parent=root).order_by('folder_name')[:3]:
                self.stdout.write(f'      │  ├─ {subfolder.folder_name}')

            if subfolders > 3:
                self.stdout.write(f'      │  └─ ... and {subfolders - 3} more')

        self.stdout.write('\n   ✅ All systems initialized and ready!')
        self.stdout.write('-' * 70)
