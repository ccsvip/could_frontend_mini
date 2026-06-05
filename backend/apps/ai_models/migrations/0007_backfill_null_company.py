"""把现存 ChatConversation.company NULL 行回填到「历史数据」公司。

多租户改造前创建的会话 company=NULL；HIGH 级修复后 fallback provider 仅在本公司池里挑，
NULL 行会落到 company_id IS NULL 分支，仍可能跨租户；统一兜底到历史数据公司，避免数据遗留漏洞。
"""

from django.db import migrations


LEGACY_COMPANY_SLUG = 'legacy-data'


def forwards(apps, schema_editor):
    Company = apps.get_model('accounts', 'Company')
    ChatConversation = apps.get_model('ai_models', 'ChatConversation')
    LLMProvider = apps.get_model('ai_models', 'LLMProvider')

    legacy = Company.objects.filter(slug=LEGACY_COMPANY_SLUG).first()
    if legacy is None:
        return

    ChatConversation.objects.filter(company__isnull=True).update(company=legacy)
    LLMProvider.objects.filter(company__isnull=True).update(company=legacy)


def backwards(apps, schema_editor):
    return


class Migration(migrations.Migration):

    dependencies = [
        ('ai_models', '0006_company_links'),
        ('accounts', '0012_normalize_legacy_group_membership'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
