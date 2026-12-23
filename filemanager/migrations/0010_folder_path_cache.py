from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('filemanager', '0009_alter_file_upload')]

    operations = [
        migrations.AddField(
            model_name='folder',
            name='path_cache',
            field=models.CharField(max_length=4096, null=True, editable=False),
        ),
        migrations.RunSQL(
            """
            WITH RECURSIVE paths(id, path) AS (
                SELECT id, CAST(folder_name AS text)
                FROM filemanager_folder WHERE parent_id IS NULL
                UNION ALL
                SELECT child.id, paths.path || '/' || child.folder_name
                FROM filemanager_folder child JOIN paths ON child.parent_id = paths.id
            )
            UPDATE filemanager_folder AS folder SET path_cache = paths.path
            FROM paths WHERE folder.id = paths.id
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
        migrations.AlterField(
            model_name='folder',
            name='path_cache',
            field=models.CharField(max_length=4096, unique=True, editable=False),
        ),
    ]
