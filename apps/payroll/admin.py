from django.contrib import admin
from django.conf import settings
from django.utils.html import format_html

from .models import Payroll, PayrollPeriod, Payslip


def _queue_pdf_generation(modeladmin, request, queryset):
    from .tasks import generate_payslip_pdf

    count = queryset.count()
    for payroll in queryset:
        generate_payslip_pdf.delay(payroll.id)
    modeladmin.message_user(request, f'Queued PDF generation for {count} payroll(s).')


_queue_pdf_generation.short_description = 'Generate payslip PDF (async)'


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display  = (
        'employee', 'year', 'month',
        'base_salary', 'deductions', 'net_salary',
        'status', 'pdf_link', 'created_at',
    )
    list_filter   = ('status', 'year', 'month')
    search_fields = (
        'employee__user__first_name',
        'employee__user__last_name',
        'employee__employee_id',
    )
    readonly_fields = ('net_salary', 'pdf_link', 'created_at')
    actions = [_queue_pdf_generation]

    @admin.display(description='Payslip PDF')
    def pdf_link(self, obj):
        if obj.pdf_file:
            url = f'{settings.MEDIA_URL}{obj.pdf_file}'
            return format_html('<a href="{}" target="_blank">⬇ Download</a>', url)
        return '—'


@admin.register(PayrollPeriod)
class PayrollPeriodAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'year', 'month', 'status')
    list_filter  = ('status', 'year')


@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display  = (
        'employee', 'period',
        'basic_salary', 'allowances', 'deductions',
        'gross_pay', 'net_pay', 'generated_at',
    )
    list_filter   = ('period',)
    search_fields = (
        'employee__user__first_name',
        'employee__user__last_name',
        'employee__employee_id',
    )
    readonly_fields = ('gross_pay', 'net_pay', 'generated_at')
