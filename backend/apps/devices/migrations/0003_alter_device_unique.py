"""把设备编号从「全局唯一」改为「公司内唯一」。

背景：多租户隔离。公司 A 与公司 B 完全可以拥有同样的设备编号 / 名称，
原先 `code = CharField(unique=True)` 会导致跨公司创建同名设备时被误判重复。
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('devices', '0002_device_company'),
    ]

    operations = [
        # 先去掉 code 字段上的全局唯一索引
        migrations.AlterField(
            model_name='device',
            name='code',
            field=models.CharField(max_length=32, verbose_name='设备编号'),
        ),
        # 再补上 (company, code) 复合唯一约束：公司内唯一即可。
        migrations.AddConstraint(
            model_name='device',
            constraint=models.UniqueConstraint(
                fields=('company', 'code'),
                name='device_unique_company_code',
            ),
        ),
    ]
