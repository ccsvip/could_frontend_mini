from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('knowledge_base', '0002_access_data'),
        ('accounts', '0009_company_userprofile'),
    ]

    operations = [
        migrations.AddField(
            model_name='knowledgedocument',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='knowledge_documents',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
    ]
