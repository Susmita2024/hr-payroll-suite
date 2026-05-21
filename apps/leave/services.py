from django.shortcuts import get_object_or_404

from .models import LeaveRequest


def validate_leave_dates(start_date, end_date):
    """Returns an error string if dates are invalid, otherwise None."""
    if end_date <= start_date:
        return "End date must be after start date."
    return None


def has_overlapping_leave(employee, start_date, end_date):
    return LeaveRequest.objects.filter(
        employee=employee,
        status__in=('pending', 'approved'),
        start_date__lte=end_date,
        end_date__gte=start_date,
    ).exists()


def create_leave_request(employee, leave_type, start_date, end_date, reason):
    return LeaveRequest.objects.create(
        employee=employee,
        leave_type=leave_type,
        start_date=start_date,
        end_date=end_date,
        reason=reason,
        status='pending',
    )


def get_pending_leaves_for_user(user):
    qs = LeaveRequest.objects.select_related(
        'employee__user', 'employee__department', 'leave_type'
    ).filter(status='pending').order_by('applied_date')

    if user.role == 'manager':
        from apps.employee.models import Department
        try:
            managed_depts = Department.objects.filter(head=user.employee_profile)
            return qs.filter(employee__department__in=managed_depts)
        except Exception:
            return qs.none()

    return qs  # hr_officer sees all pending


def approve_leave_request(leave_id, approver):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    leave.status = 'approved'
    leave.approved_by = approver
    leave.save()
    return leave


def reject_leave_request(leave_id, approver):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    leave.status = 'rejected'
    leave.approved_by = approver
    leave.save()
    return leave
