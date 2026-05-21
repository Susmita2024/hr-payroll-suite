from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('payroll', '0002_payroll'),
    ]

    operations = [
        migrations.AddField(
            model_name='payroll',
            name='pdf_file',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
    ]
