from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0027_point_is_show'),
    ]

    operations = [
        migrations.AddField(
            model_name='resource',
            name='object_key',
            field=models.CharField(blank=True, default='', max_length=512, verbose_name='MinIO 对象键'),
        ),
        migrations.CreateModel(
            name='MinioConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('endpoint', models.CharField(blank=True, default='', help_text='例如 minio.example.com:9000；留空则使用 backend/.env 的 MINIO_ENDPOINT', max_length=255, verbose_name='Endpoint（host:port，不带协议）')),
                ('access_key', models.CharField(blank=True, default='', max_length=255, verbose_name='Access Key')),
                ('secret_key', models.CharField(blank=True, default='', max_length=255, verbose_name='Secret Key')),
                ('bucket_name', models.CharField(blank=True, default='', help_text='视频上传的目标桶；留空则使用 backend/.env 的 MINIO_BUCKET_NAME', max_length=255, verbose_name='Bucket 名称')),
                ('secure', models.BooleanField(default=False, help_text='HTTPS 访问 MinIO 时勾选', verbose_name='使用 HTTPS')),
                ('region', models.CharField(blank=True, default='', help_text='可选；不填则后端默认使用 us-east-1', max_length=64, verbose_name='区域')),
                ('public_base_url', models.URLField(blank=True, default='', help_text='上传完成后拼接成可播放 URL 的基址，例如 https://cdn.example.com/<bucket>。留空则使用 endpoint 自动拼接。', max_length=512, verbose_name='对外访问基址')),
                ('video_max_size_mb', models.PositiveIntegerField(default=1024, help_text='默认 1024MB（即 1GB）。前端在选择文件时会先按这个值预校验，后端签名时也会再次校验。', verbose_name='视频上传大小上限（MB）')),
                ('presigned_url_expires_seconds', models.PositiveIntegerField(default=3600, help_text='预签名 PUT URL 的有效期；默认 1 小时。', verbose_name='直传 URL 有效期（秒）')),
                ('is_active', models.BooleanField(default=True, help_text='关闭后视频上传将不再走 MinIO 直传（只允许填写云端 URL）。', verbose_name='启用 MinIO 直传')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='更新时间')),
            ],
            options={
                'verbose_name': 'MinIO 配置',
                'verbose_name_plural': 'MinIO 配置',
            },
        ),
    ]
