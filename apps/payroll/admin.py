from django.contrib import admin
from .models import Payroll, PayrollPeriod, Payslip


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ('employee', 'year', 'month', 'base_salary', 'deductions', 'net_salary', 'status', 'created_at')
    list_filter = ('status', 'year', 'month')
    search_fields = ('employee__user__first_name', 'employee__user__last_name', 'employee__employee_id')
    readonly_fields = ('net_salary', 'created_at')


@admin.register(PayrollPeriod)
class PayrollPeriodAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'year', 'month', 'status')
    list_filter = ('status', 'year')


@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display = ('employee', 'period', 'basic_salary', 'allowances', 'deductions', 'gross_pay', 'net_pay', 'generated_at')
    list_filter = ('period',)
    search_fields = ('employee__user__first_name', 'employee__user__last_name', 'employee__employee_id')
    readonly_fields = ('gross_pay', 'net_pay', 'generated_at')
