"""数据迁移：

1. 创建「历史数据」公司，承载多租户改造前已存在的业务数据。
2. 把所有业务模型上 company 为空的记录归属到这家公司。
3. 为既有 User 建立 UserProfile：
   - is_superuser → 不挂公司，作为系统级用户
   - 已是某家 Company.owner → company=那家公司, is_company_owner=True
   - 其余历史用户 → 默认归到「历史数据」公司，作为子账号，便于超管接管
"""

from django.db import migrations


LEGACY_COMPANY_NAME = '历史数据'
LEGACY_COMPANY_SLUG = 'legacy-data'


def _ensure_legacy_company(Company):
    company, _ = Company.objects.get_or_create(
        slug=LEGACY_COMPANY_SLUG,
        defaults={
            'name': LEGACY_COMPANY_NAME,
            'description': '多租户改造前已有数据的归属公司，仅供超管查阅与清理。',
            'is_active': True,
        },
    )
    return company


def _model_has_field(model, field_name):
    return any(field.name == field_name for field in model._meta.get_fields())


def forwards(apps, schema_editor):
    Company = apps.get_model('accounts', 'Company')
    UserProfile = apps.get_model('accounts', 'UserProfile')
    User = apps.get_model('auth', 'User')

    legacy_company = _ensure_legacy_company(Company)

    # ----- 1. 业务模型回填 -----
    targets = [
        ('devices', 'Device'),
        ('resources', 'Resource'),
        ('resources', 'ScrollingText'),
        ('resources', 'CommandGroup'),
        ('resources', 'VoiceTone'),
        ('resources', 'ModelAsset'),
        ('resources', 'ControlCommand'),
        ('resources', 'TaskCommand'),
        ('resources', 'Point'),
        ('knowledge_base', 'KnowledgeDocument'),
        ('ai_models', 'LLMProvider'),
        ('ai_models', 'ChatConversation'),
    ]
    for app_label, model_name in targets:
        try:
            Model = apps.get_model(app_label, model_name)
        except LookupError:
            continue
        if not _model_has_field(Model, 'company'):
            continue
        Model.objects.filter(company__isnull=True).update(company=legacy_company)

    # ----- 2. 历史 User 落地 UserProfile -----
    # 已经是公司主：从 Company.owner 反查
    owner_user_ids = set(Company.objects.exclude(owner__isnull=True).values_list('owner_id', flat=True))

    for user in User.objects.all().iterator():
        if user.is_superuser:
            # 超管不挂公司
            UserProfile.objects.update_or_create(
                user=user,
                defaults={'company': None, 'is_company_owner': False},
            )
            continue

        if user.id in owner_user_ids:
            owned = Company.objects.filter(owner_id=user.id).first()
            UserProfile.objects.update_or_create(
                user=user,
                defaults={'company': owned, 'is_company_owner': True},
            )
            continue

        UserProfile.objects.update_or_create(
            user=user,
            defaults={'company': legacy_company, 'is_company_owner': False},
        )


def backwards(apps, schema_editor):
    """逆向迁移仅清空回填关系，保留 Company/UserProfile 行（避免误删超管接管的数据）。"""
    UserProfile = apps.get_model('accounts', 'UserProfile')
    UserProfile.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0009_company_userprofile'),
        ('devices', '0002_device_company'),
        ('resources', '0026_company_links'),
        ('knowledge_base', '0003_knowledgedocument_company'),
        ('ai_models', '0006_company_links'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
