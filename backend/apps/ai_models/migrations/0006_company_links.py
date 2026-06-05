from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('ai_models', '0005_chat_summary_message_feedback'),
        ('accounts', '0009_company_userprofile'),
    ]

    operations = [
        migrations.AddField(
            model_name='llmprovider',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='llm_providers',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='chatconversation',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='chat_conversations',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
    ]
