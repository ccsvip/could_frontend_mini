"""种入「公司与配额」菜单（仅超级管理员可见）。

- 菜单 /companies：超管视角才会出现，普通公司主与子账号都不可见。
  这里靠 services/permissions.py 已有的「super-admin only menu」语义来保证：
  Menu 只要落库且 is_active=True，超管的 /me 就会读到；非超管的菜单走权限点反推，
  本菜单没有挂任何 PermissionPoint，所以非超管不会出现。
"""

from django.db import migrations


SUPER_ADMIN_ONLY_MENUS = [
    {
        'key': '/companies',
        'name': '公司与配额',
        'path': '/companies',
        'icon': 'BankOutlined',
        'sort_order': 60,
    },
]


def forwards(apps, schema_editor):
    Menu = apps.get_model('accounts', 'Menu')
    for spec in SUPER_ADMIN_ONLY_MENUS:
        Menu.objects.update_or_create(
            key=spec['key'],
            defaults={
                'name': spec['name'],
                'path': spec['path'],
                'icon': spec['icon'],
                'sort_order': spec['sort_order'],
                'is_active': True,
                'parent': None,
            },
        )


def backwards(apps, schema_editor):
    Menu = apps.get_model('accounts', 'Menu')
    Menu.objects.filter(key__in=[item['key'] for item in SUPER_ADMIN_ONLY_MENUS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0013_company_storage_quota_bytes'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
