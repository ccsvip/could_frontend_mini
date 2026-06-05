from django.db import migrations, models
import django.db.models.deletion


MODULE_MENU_MAP = {
    'access_control': '/access-control',
    'account_applications': '/account-applications',
    'devices': '/devices',
    'knowledge_base': '/knowledge-base',
    'resources': '/resources',
    'commands': '/commands',
    'ai_models': '/ai-models',
}


def add_rbac_columns_if_missing(apps, schema_editor):
    Permission = apps.get_model('auth', 'Permission')
    Menu = apps.get_model('accounts', 'Menu')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')
    table_name = PermissionPoint._meta.db_table

    with schema_editor.connection.cursor() as cursor:
        columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(cursor, table_name)
        }

    if 'menu_id' not in columns:
        field = models.ForeignKey(
            Menu,
            blank=True,
            null=True,
            on_delete=django.db.models.deletion.SET_NULL,
            related_name='permission_points',
            verbose_name='menu',
        )
        field.set_attributes_from_name('menu')
        schema_editor.add_field(PermissionPoint, field)

    if 'auth_permission_id' not in columns:
        field = models.ForeignKey(
            Permission,
            blank=True,
            null=True,
            on_delete=django.db.models.deletion.SET_NULL,
            related_name='permission_points',
            verbose_name='Django RBAC permission',
        )
        field.set_attributes_from_name('auth_permission')
        schema_editor.add_field(PermissionPoint, field)


def seed_rbac(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    Menu = apps.get_model('accounts', 'Menu')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')
    Role = apps.get_model('accounts', 'Role')
    UserRole = apps.get_model('accounts', 'UserRole')

    content_type, _ = ContentType.objects.get_or_create(app_label='accounts', model='permissionpoint')
    menu_by_path = {menu.path: menu for menu in Menu.objects.all()}

    permission_by_point_id = {}
    for permission_point in PermissionPoint.objects.all():
        path = MODULE_MENU_MAP.get(permission_point.module)
        if path is None:
            prefix = permission_point.code.split('.', 1)[0]
            path = MODULE_MENU_MAP.get(prefix)
        menu = menu_by_path.get(path)
        auth_permission, _ = Permission.objects.update_or_create(
            content_type=content_type,
            codename=permission_point.code,
            defaults={'name': permission_point.name},
        )
        permission_point.menu = menu
        permission_point.auth_permission = auth_permission
        permission_point.save(update_fields=['menu', 'auth_permission'])
        permission_by_point_id[permission_point.id] = auth_permission

    for role in Role.objects.prefetch_related('permission_points').all():
        group_name = '管理员' if role.code == 'admin' else role.name
        group, _ = Group.objects.get_or_create(name=group_name)
        permissions = [
            permission_by_point_id[permission_point.id]
            for permission_point in role.permission_points.all()
            if permission_point.id in permission_by_point_id
        ]
        group.permissions.set(permissions)
        for binding in UserRole.objects.filter(role=role).select_related('user'):
            binding.user.groups.add(group)


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0007_access_management_data'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(add_rbac_columns_if_missing, migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='permissionpoint',
                    name='menu',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='permission_points',
                        to='accounts.menu',
                        verbose_name='所属菜单',
                    ),
                ),
                migrations.AddField(
                    model_name='permissionpoint',
                    name='auth_permission',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='permission_points',
                        to='auth.permission',
                        verbose_name='Django RBAC 权限',
                    ),
                ),
            ],
        ),
        migrations.RunPython(seed_rbac, migrations.RunPython.noop),
    ]
