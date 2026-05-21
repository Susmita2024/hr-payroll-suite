from django.contrib import admin
from .models import LeaveType, LeaveRequest, LeaveBalance


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'annual_quota')
    search_fields = ('name',)


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'start_date', 'end_date', 'status', 'applied_date')
    list_filter = ('status', 'leave_type')
    search_fields = ('employee__user__first_name', 'employee__user__last_name', 'employee__employee_id')
    readonly_fields = ('applied_date',)


@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'year', 'allocated', 'used', 'remaining')
    list_filter = ('leave_type', 'year')
    search_fields = ('employee__user__first_name', 'employee__user__last_name', 'employee__employee_id')
