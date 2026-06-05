"""收敛历史「管理员」组成员关系。

迁移 0010 在创建 UserProfile 时把非 owner 历史用户标为子账号，但没有动他们的 Django Group：
若历史上他们被挂在「管理员」组，则仍会拥有该组全部权限（含 users.*）。
本迁移把所有 is_company_owner=False 的非超管用户从「管理员」组移除，并补加进「子账号」组（按需重建权限）。
"""

from django.db import migrations


ADMIN_GROUP_NAME = '管理员'
COMPANY_MEMBER_GROUP_NAME = '子账号'


def forwards(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    UserProfile = apps.get_model('accounts', 'UserProfile')
    PermissionPoint = apps.get_model('accounts', 'PermissionPoint')

    admin_group = Group.objects.filter(name=ADMIN_GROUP_NAME).first()

    member_group, member_group_created = Group.objects.get_or_create(name=COMPANY_MEMBER_GROUP_NAME)
    if member_group_created:
        # 子账号默认权限：仅 .view 类，且不含超管专属、不含 users.*
        view_codes = list(
            PermissionPoint.objects.filter(is_active=True, code__endswith='.view')
            .exclude(code__startswith='access_control.')
            .exclude(code__startswith='account_applications.')
            .exclude(code__startswith='users.')
            .values_list('auth_permission_id', flat=True)
        )
        view_permissions = Permission.objects.filter(id__in=[code for code in view_codes if code is not None])
        member_group.permissions.set(view_permissions)

    # 非 owner、非超管的用户：从「管理员」组移除、加入「子账号」组。
    profiles = UserProfile.objects.select_related('user').filter(is_company_owner=False)
    for profile in profiles:
        user = profile.user
        if user is None or user.is_superuser:
            continue
        if admin_group is not None:
            user.groups.remove(admin_group)
        user.groups.add(member_group)


def backwards(apps, schema_editor):
    """逆向迁移不还原 group 关系（避免误授予权限）。"""
    return


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0011_seed_user_management'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
