from django.db import migrations

LEAVE_TYPES = [
    {'name': 'Casual', 'annual_quota': 12},
    {'name': 'Sick', 'annual_quota': 5},
    {'name': 'Annual', 'annual_quota': 20},
]


def seed_leave_types(apps, schema_editor):
    LeaveType = apps.get_model('leave', 'LeaveType')
    for lt in LEAVE_TYPES:
        LeaveType.objects.get_or_create(name=lt['name'], defaults={'annual_quota': lt['annual_quota']})


def remove_leave_types(apps, schema_editor):
    LeaveType = apps.get_model('leave', 'LeaveType')
    LeaveType.objects.filter(name__in=[lt['name'] for lt in LEAVE_TYPES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('leave', '0002_leave_model_updates'),
    ]

    operations = [
        migrations.RunPython(seed_leave_types, remove_leave_types),
    ]
