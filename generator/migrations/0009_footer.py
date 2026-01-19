# Generated migration for Footer model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('filemanager', '0001_initial'),
        ('generator', '0008_alter_xmlpage_file'),
    ]

    operations = [
        migrations.CreateModel(
            name='Footer',
            fields=[
                ('id', models.BigAutoField(auto_created=True,
                 primary_key=True, serialize=False, verbose_name='ID')),
                ('contact_name', models.CharField(
                    blank=True, help_text='Custom contact person name for the department', max_length=255, null=True)),
                ('contact_phone', models.CharField(
                    blank=True, help_text='Custom contact phone number', max_length=50, null=True)),
                ('contact_email', models.EmailField(
                    blank=True, help_text='Custom contact email address', max_length=254, null=True)),
                ('folder', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,
                 related_name='footer', to='filemanager.folder')),
            ],
            options={
                'app_label': 'generator',
            },
        ),
    ]
