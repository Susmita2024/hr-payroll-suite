from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    """
    Aligns leave models with task-08 spec:
    - Renames max_days_per_year → annual_quota on LeaveType
    - Renames created_at → applied_date on LeaveRequest
    - Changes leave_type FK to PROTECT (prevents accidental type deletion)
    - Adds related_name on leave_type FK
    - Adds Meta ordering and verbose names
    - Adds LeaveBalance model for Phase 3 accrual tracking
    """

    dependencies = [
        ('leave', '0001_initial'),
        ('employee', '0001_initial'),
    ]

    operations = [
        # --- LeaveType ---
        migrations.RenameField(
            model_name='leavetype',
            old_name='max_days_per_year',
            new_name='annual_quota',
        ),
        migrations.AlterField(
            model_name='leavetype',
            name='annual_quota',
            field=models.PositiveIntegerField(help_text='Maximum days allowed per year'),
        ),
        migrations.AlterModelOptions(
            name='leavetype',
            options={'verbose_name': 'Leave Type', 'verbose_name_plural': 'Leave Types'},
        ),

        # --- LeaveRequest ---
        migrations.RenameField(
            model_name='leaverequest',
            old_name='created_at',
            new_name='applied_date',
        ),
        migrations.AlterField(
            model_name='leaverequest',
            name='leave_type',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='leave_requests',
                to='leave.leavetype',
            ),
        ),
        migrations.AlterModelOptions(
            name='leaverequest',
            options={
                'verbose_name': 'Leave Request',
                'verbose_name_plural': 'Leave Requests',
                'ordering': ['-applied_date'],
            },
        ),

        # --- LeaveBalance (Phase 3 prep) ---
        migrations.CreateModel(
            name='LeaveBalance',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('year', models.PositiveIntegerField()),
                ('allocated', models.PositiveIntegerField(default=0)),
                ('used', models.PositiveIntegerField(default=0)),
                ('employee', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='leave_balances',
                    to='employee.employee',
                )),
                ('leave_type', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='balances',
                    to='leave.leavetype',
                )),
            ],
            options={
                'verbose_name': 'Leave Balance',
                'verbose_name_plural': 'Leave Balances',
            },
        ),
        migrations.AlterUniqueTogether(
            name='leavebalance',
            unique_together={('employee', 'leave_type', 'year')},
        ),
    ]
