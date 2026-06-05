"""种入「用户管理」菜单与 users.* 权限点。

- 菜单 /users：仅公司主可见（在 services/permissions.py 的 COMPANY_OWNER_ONLY_MENU_PATHS 中）。
- 权限点：users.view / users.create / users.update / users.delete。
- 同步把这些权限点挂到默认「管理员」用户组（公司主）。
"""

from django.db import migrations


SUPER_ADMIN_PERMISSION_PREFIXES = ('access_control.',)
ADMIN_GROUP_NAME = '管理员'
COMPANY_MEMBER_GROUP_NAME = '子账号'


def _content_type_for(apps, model):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    return ContentType.objects.get_for_model(model)


def _ensure_auth_permission(apps, permission_point):
    Permission = apps.get_model('auth', 'Permission')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')
    content_type = _content_type_for(apps, PermissionPoint)
    permission, _ = Permission.objects.update_or_create(
        content_type=content_type,
        codename=permission_point.code,
        defaults={'name': permission_point.name},
    )
    if permission_point.auth_permission_id != permission.id:
        permission_point.auth_permission = permission
        permission_point.save(update_fields=['auth_permission'])
    return permission


def forwards(apps, schema_editor):
    Menu = apps.get_model('accounts', 'Menu')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    menu, _ = Menu.objects.update_or_create(
        key='/users',
        defaults={
            'name': '用户管理',
            'path': '/users',
            'icon': 'TeamOutlined',
            'sort_order': 50,
            'is_active': True,
            'parent': None,
        },
    )

    permissions_definition = [
        {
            'name': '查看子账号',
            'code': 'users.view',
            'module': 'users',
            'description': '允许查看本公司内的全部子账号',
        },
        {
            'name': '创建子账号',
            'code': 'users.create',
            'module': 'users',
            'description': '允许在本公司内开通新的子账号',
        },
        {
            'name': '编辑子账号',
            'code': 'users.update',
            'module': 'users',
            'description': '允许调整子账号的可访问权限/启用状态/重置密码',
        },
        {
            'name': '删除子账号',
            'code': 'users.delete',
            'module': 'users',
            'description': '允许停用或删除本公司内子账号',
        },
    ]
    permission_points = []
    for spec in permissions_definition:
        point, _ = PermissionPoint.objects.update_or_create(
            code=spec['code'],
            defaults={**spec, 'menu': menu, 'is_active': True},
        )
        if point.menu_id != menu.id:
            point.menu = menu
            point.save(update_fields=['menu'])
        _ensure_auth_permission(apps, point)
        permission_points.append(point)

    # 「管理员」组并入 users.* 全部权限。
    admin_group, _ = Group.objects.get_or_create(name=ADMIN_GROUP_NAME)
    permission_ids_to_add = [
        point.auth_permission_id for point in permission_points if point.auth_permission_id is not None
    ]
    if permission_ids_to_add:
        admin_group.permissions.add(*Permission.objects.filter(id__in=permission_ids_to_add))


def backwards(apps, schema_editor):
    Menu = apps.get_model('accounts', 'Menu')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')
    PermissionPoint.objects.filter(code__startswith='users.').delete()
    Menu.objects.filter(key='/users').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0010_seed_legacy_tenant_data'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
