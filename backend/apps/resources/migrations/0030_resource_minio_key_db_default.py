"""给 resources_resource 几个「正在被废弃但仍在 DB schema 里」的列补上 server-side default�?

背景�?
- migrations 0026 / 0028 / 0029 给 resources_resource 加了 company_id / file_size / minio_key 三列�?
- apps/resources/models.py 已经把这些字段从模型里拿掉（多租户/MinIO 改造未完成的中间态）�?
- ORM INSERT 不再带这几列；PostgreSQL 上 minio_key 是 NOT NULL 却没�?DEFAULT，造成
  "null value in column \"minio_key\" of relation \"resources_resource\" violates not-null constraint"
  让所有视频/图片资源新建接口直接 400�?

最小修复：用 RunSQL 给这一列补上 server-side `DEFAULT ''`（其余两列已经�?nullable，无需处理），
让模型即使不声明该字段，PostgreSQL 也能在 INSERT 时自动填空串，从而恢复创建能力�?
彻底清理（连同删列、删除 Company/UserProfile）应作为后续完整重构提交，不在本补丁范围内�?
"""

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0029_alter_resource_minio_key'),
    ]

    operations = [
        migrations.RunSQL(
            sql="ALTER TABLE resources_resource ALTER COLUMN minio_key SET DEFAULT '';",
            reverse_sql="ALTER TABLE resources_resource ALTER COLUMN minio_key DROP DEFAULT;",
        ),
    ]
