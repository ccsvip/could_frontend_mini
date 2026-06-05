from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0025_taskcommandstep_wait_for_inner_tasks'),
        ('accounts', '0009_company_userprofile'),
    ]

    operations = [
        migrations.AddField(
            model_name='resource',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='resources',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='scrollingtext',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='scrolling_texts',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='commandgroup',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='command_groups',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='voicetone',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='voice_tones',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='modelasset',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='model_assets',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='controlcommand',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='control_commands',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='taskcommand',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='task_commands',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
        migrations.AddField(
            model_name='point',
            name='company',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name='points',
                to='accounts.company',
                verbose_name='所属公司',
            ),
        ),
    ]
