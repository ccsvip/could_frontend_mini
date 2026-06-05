from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0005_accountapplication_username'),
    ]

    operations = [
        migrations.AddField(
            model_name='accountapplication',
            name='company_name',
            field=models.CharField(blank=True, default='', max_length=128, verbose_name='企业名称'),
        ),
        migrations.AddField(
            model_name='accountapplication',
            name='password_hash',
            field=models.CharField(blank=True, default='', editable=False, max_length=128, verbose_name='登录密码哈希'),
        ),
    ]
