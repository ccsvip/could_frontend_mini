from django.db import migrations, models


def sync_django_admin_log_sequence(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return

    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT setval(
                pg_get_serial_sequence('django_admin_log', 'id'),
                GREATEST((SELECT COALESCE(MAX(id), 1) FROM django_admin_log), 1),
                (SELECT COUNT(*) > 0 FROM django_admin_log)
            )
            """
        )


class Migration(migrations.Migration):

    dependencies = [
        ('admin', '0003_logentry_add_action_flag_choices'),
        ('resources', '0031_taskcommand_is_uploaded'),
    ]

    operations = [
        migrations.RunPython(sync_django_admin_log_sequence, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='minioconfig',
            name='is_active',
            field=models.BooleanField(
                default=True,
                help_text='关闭后视频上传将不再走对象存储直传（只允许填写云端 URL）。',
                verbose_name='启用视频直传',
            ),
        ),
    ]
