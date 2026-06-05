from django.db import migrations


def seed_access_management_data(apps, schema_editor):
    Menu = apps.get_model('accounts', 'Menu')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')

    Menu.objects.update_or_create(
        key='/access-control',
        defaults={
            'name': '权限管理',
            'path': '/access-control',
            'icon': 'ApartmentOutlined',
            'sort_order': 998,
            'is_active': True,
            'parent': None,
        },
    )

    permissions = [
        {
            'name': '查看权限管理',
            'code': 'access_control.view',
            'module': 'access_control',
            'description': '允许查看角色、菜单和权限配置',
            'is_active': True,
        },
        {
            'name': '更新角色权限',
            'code': 'access_control.update',
            'module': 'access_control',
            'description': '允许修改角色绑定的菜单和权限点',
            'is_active': True,
        },
    ]
    for permission in permissions:
        PermissionPoint.objects.update_or_create(
            code=permission['code'],
            defaults=permission,
        )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0006_accountapplication_company_password'),
    ]

    operations = [
        migrations.RunPython(seed_access_management_data, migrations.RunPython.noop),
    ]
