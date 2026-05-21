from django.db import migrations

UPDATED_QUOTAS = {
    'Casual': 12,
    'Sick': 5,
    'Annual': 20,
}


def update_leave_quotas(apps, schema_editor):
    LeaveType = apps.get_model('leave', 'LeaveType')
    for name, quota in UPDATED_QUOTAS.items():
        LeaveType.objects.filter(name=name).update(annual_quota=quota)


def revert_leave_quotas(apps, schema_editor):
    original = {'Casual': 10, 'Sick': 14, 'Annual': 20}
    LeaveType = apps.get_model('leave', 'LeaveType')
    for name, quota in original.items():
        LeaveType.objects.filter(name=name).update(annual_quota=quota)


class Migration(migrations.Migration):

    dependencies = [
        ('leave', '0003_seed_leave_types'),
    ]

    operations = [
        migrations.RunPython(update_leave_quotas, revert_leave_quotas),
    ]
