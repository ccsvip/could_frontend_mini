"""清洗历史脏数据。

背景：早期版本会把 MinIO 的绝对 publicUrl 写进 Resource.cloud_url。
换 MinIO 服务器 / 协议 / 端口后这些绝对地址会失效。

正确做法是用 object_key 在序列化时实时拼播放 URL。这条迁移把所有
"既有 object_key、cloud_url 又是 minio 绝对地址" 的视频记录的 cloud_url 清空。

判定规则（保守，绝不误伤用户手填的外部 URL）：
- resource_type == 'video'
- object_key 非空
- cloud_url 末尾以 "/<object_key>" 结束（说明就是 MinIO 拼出来的那个 URL）
"""

from django.db import migrations


def clear_minio_polluted_cloud_url(apps, schema_editor):
    Resource = apps.get_model('resources', 'Resource')
    qs = Resource.objects.filter(resource_type='video').exclude(object_key='').exclude(cloud_url='')
    cleared = 0
    for resource in qs.iterator():
        cloud_url = (resource.cloud_url or '').rstrip('/')
        object_key = (resource.object_key or '').lstrip('/')
        if not cloud_url or not object_key:
            continue
        # 只清"看起来就是 MinIO 拼出来的那个 URL"的记录，
        # 用户手填的第三方 CDN URL（不会以 object_key 结尾）一律保留。
        if cloud_url.endswith('/' + object_key):
            resource.cloud_url = ''
            resource.save(update_fields=['cloud_url'])
            cleared += 1


def noop_reverse(apps, schema_editor):
    # 单向清洗：回滚不需要恢复脏数据。
    return None


class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0029_drop_minio_presigned_url_expires_seconds'),
    ]

    operations = [
        migrations.RunPython(clear_minio_polluted_cloud_url, noop_reverse),
    ]
