from django.contrib.auth.hashers import make_password
from django.db import migrations


def mark_empty_passwords_unusable(apps, schema_editor):
    """An empty password field never matched any password; record that explicitly."""
    ChakraUser = apps.get_model('chakra_auth', 'ChakraUser')
    for user in ChakraUser.objects.filter(password=''):
        user.password = make_password(None)
        user.save(update_fields=['password'])


class Migration(migrations.Migration):

    dependencies = [
        ('chakra_auth', '0002_chakrauser_full_name'),
    ]

    operations = [
        migrations.RunPython(mark_empty_passwords_unusable, migrations.RunPython.noop),
    ]
