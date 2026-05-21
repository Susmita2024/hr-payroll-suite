from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from rest_framework import viewsets

from apps.employee.decorators import role_required
from apps.employee.permissions import IsAnyRole, IsHROrPayrollAdmin
from .forms import LeaveRequestForm
from .models import LeaveType, LeaveRequest
from .serializers import LeaveTypeSerializer, LeaveRequestSerializer
from .services import (
    has_overlapping_leave,
    create_leave_request,
    get_pending_leaves_for_user,
    approve_leave_request,
    reject_leave_request,
)


class LeaveTypeViewSet(viewsets.ModelViewSet):
    queryset = LeaveType.objects.all()
    serializer_class = LeaveTypeSerializer
    permission_classes = [IsAnyRole]


class LeaveRequestViewSet(viewsets.ModelViewSet):
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAnyRole]

    def get_queryset(self):
        user = self.request.user
        qs = LeaveRequest.objects.select_related('employee', 'leave_type', 'approved_by').all()

        if user.role in ('hr_officer', 'payroll_admin'):
            return qs

        if user.role == 'manager':
            # Manager sees requests from their department(s)
            from apps.employee.models import Department
            try:
                managed_depts = Department.objects.filter(head=user.employee_profile)
                return qs.filter(employee__department__in=managed_depts)
            except Exception:
                return qs.none()

        # Employee sees only their own requests
        try:
            return qs.filter(employee=user.employee_profile)
        except Exception:
            return qs.none()


# ── HTML Views ────────────────────────────────────────────────────────────────

@login_required
def leave_request_list(request):
    try:
        employee = request.user.employee_profile
        leave_requests = LeaveRequest.objects.select_related(
            'leave_type', 'approved_by__user'
        ).filter(employee=employee)
    except Exception:
        leave_requests = LeaveRequest.objects.none()

    pending_count = leave_requests.filter(status='pending').count()
    approved_count = leave_requests.filter(status='approved').count()

    return render(request, 'leave/leave_request_list.html', {
        'leave_requests': leave_requests,
        'pending_count': pending_count,
        'approved_count': approved_count,
    })


@login_required
def leave_request_create(request):
    try:
        employee = request.user.employee_profile
    except Exception:
        messages.error(request, 'No employee profile is linked to your account.')
        return redirect('dashboard')

    form = LeaveRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        start_date = form.cleaned_data['start_date']
        end_date = form.cleaned_data['end_date']

        if has_overlapping_leave(employee, start_date, end_date):
            form.add_error(
                None,
                'You already have a pending or approved leave request for overlapping dates.'
            )
        else:
            create_leave_request(
                employee=employee,
                leave_type=form.cleaned_data['leave_type'],
                start_date=start_date,
                end_date=end_date,
                reason=form.cleaned_data['reason'],
            )
            messages.success(request, 'Your leave request has been submitted successfully.')
            return redirect('leave-request-list')

    return render(request, 'leave/leave_request_form.html', {'form': form})


@role_required('manager', 'hr_officer')
def pending_leaves(request):
    leave_requests = get_pending_leaves_for_user(request.user)
    return render(request, 'leave/leave_approval.html', {
        'leave_requests': leave_requests,
        'total_count': leave_requests.count(),
    })


@role_required('manager', 'hr_officer')
def approve_leave(request, leave_id):
    if request.method != 'POST':
        return redirect('pending-leaves')
    try:
        approver = request.user.employee_profile
    except Exception:
        approver = None
    approve_leave_request(leave_id, approver)
    messages.success(request, 'Leave request has been approved.')
    return redirect('pending-leaves')


@role_required('manager', 'hr_officer')
def reject_leave(request, leave_id):
    if request.method != 'POST':
        return redirect('pending-leaves')
    try:
        approver = request.user.employee_profile
    except Exception:
        approver = None
    reject_leave_request(leave_id, approver)
    messages.success(request, 'Leave request has been rejected.')
    return redirect('pending-leaves')
