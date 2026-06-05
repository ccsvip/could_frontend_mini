"""把跨公司必然冲突的 unique 字段改为「(公司, 字段)」复合唯一。

涉及：
- ModelAsset.name
- VoiceTone.voice_code
- ControlCommand.command_code
- TaskCommand.command_code
- Point.command
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0026_company_links'),
    ]

    operations = [
        # 先去掉旧的全局 unique，再加复合唯一约束。
        migrations.AlterField(
            model_name='modelasset',
            name='name',
            field=models.CharField(max_length=128, verbose_name='模型名称'),
        ),
        migrations.AddConstraint(
            model_name='modelasset',
            constraint=models.UniqueConstraint(
                fields=['company', 'name'],
                name='unique_model_asset_name_per_company',
            ),
        ),
        migrations.AlterField(
            model_name='voicetone',
            name='voice_code',
            field=models.CharField(max_length=128, verbose_name='音色标识'),
        ),
        migrations.AddConstraint(
            model_name='voicetone',
            constraint=models.UniqueConstraint(
                fields=['company', 'voice_code'],
                name='unique_voice_tone_voice_code_per_company',
            ),
        ),
        migrations.AlterField(
            model_name='controlcommand',
            name='command_code',
            field=models.CharField(max_length=128, verbose_name='指令'),
        ),
        migrations.AddConstraint(
            model_name='controlcommand',
            constraint=models.UniqueConstraint(
                fields=['company', 'command_code'],
                name='unique_control_command_code_per_company',
            ),
        ),
        migrations.AlterField(
            model_name='taskcommand',
            name='command_code',
            field=models.CharField(max_length=128, verbose_name='指令'),
        ),
        migrations.AddConstraint(
            model_name='taskcommand',
            constraint=models.UniqueConstraint(
                fields=['company', 'command_code'],
                name='unique_task_command_code_per_company',
            ),
        ),
        migrations.AlterField(
            model_name='point',
            name='command',
            field=models.CharField(max_length=128, verbose_name='点位命令'),
        ),
        migrations.AddConstraint(
            model_name='point',
            constraint=models.UniqueConstraint(
                fields=['company', 'command'],
                name='unique_point_command_per_company',
            ),
        ),
    ]
