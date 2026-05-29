from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0028_minio_config_and_resource_object_key'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='minioconfig',
            name='presigned_url_expires_seconds',
        ),
    ]
