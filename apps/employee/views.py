from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from rest_framework import viewsets

from .decorators import role_required
from .models import Department, Position, Employee
from .permissions import IsHROrPayrollAdmin, IsManagerOrHR
from .serializers import DepartmentSerializer, PositionSerializer, EmployeeSerializer

_ROLE_REDIRECT = {
    'payroll_admin': 'dashboard',
    'hr_officer': 'dashboard',
    'manager': 'dashboard',
    'employee': 'dashboard',
}


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'auth/login.html')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect(_ROLE_REDIRECT.get(user.role, 'dashboard'))

        messages.error(request, 'Invalid username or password. Please try again.')

    return render(request, 'auth/login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been signed out successfully.')
    return redirect('login')


@login_required
def dashboard_view(request):
    from django.utils import timezone

    today = timezone.now().date()
    hour = timezone.now().hour
    if hour < 12:
        greeting = 'morning'
    elif hour < 17:
        greeting = 'afternoon'
    else:
        greeting = 'evening'

    employee = None
    recent_leaves = []
    latest_payslip = None
    leave_counts = {'total': 0, 'pending': 0, 'approved': 0}

    try:
        employee = Employee.objects.select_related('department', 'position').get(user=request.user)
        all_leaves = employee.leave_requests.select_related('leave_type')
        leave_counts = {
            'total': all_leaves.count(),
            'pending': all_leaves.filter(status='pending').count(),
            'approved': all_leaves.filter(status='approved').count(),
        }
        recent_leaves = all_leaves.order_by('-applied_date')[:5]
        latest_payslip = employee.payslips.select_related('period').order_by(
            '-period__year', '-period__month'
        ).first()
    except Employee.DoesNotExist:
        pass

    return render(request, 'dashboard.html', {
        'employee': employee,
        'recent_leaves': recent_leaves,
        'latest_payslip': latest_payslip,
        'leave_counts': leave_counts,
        'today': today,
        'greeting': greeting,
    })


@login_required
@role_required('hr_officer', 'manager')
def employee_list_view(request):
    user = request.user
    if user.role == 'hr_officer':
        employees = Employee.objects.select_related('user', 'department', 'position').all()
    else:
        # Manager sees only employees in departments they head
        try:
            managed_depts = Department.objects.filter(head=user.employee_profile)
            employees = Employee.objects.select_related('user', 'department', 'position').filter(
                department__in=managed_depts
            )
        except Employee.DoesNotExist:
            employees = Employee.objects.none()

    active_count = employees.filter(status='active').count()
    return render(request, 'employee/employee_list.html', {
        'employees': employees,
        'active_count': active_count,
    })


def handler_403(request, exception=None):
    return render(request, '403.html', status=403)


def handler_404(request, exception=None):
    return render(request, '404.html', status=404)


def handler_500(request):
    return render(request, '500.html', status=500)


# --- DRF ViewSets (API) ---

class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsHROrPayrollAdmin]


class PositionViewSet(viewsets.ModelViewSet):
    queryset = Position.objects.all()
    serializer_class = PositionSerializer
    permission_classes = [IsHROrPayrollAdmin]


class EmployeeViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeSerializer
    permission_classes = [IsManagerOrHR]

    def get_queryset(self):
        user = self.request.user
        qs = Employee.objects.select_related('user', 'department', 'position').all()
        if user.role == 'manager':
            try:
                managed_depts = Department.objects.filter(head=user.employee_profile)
                return qs.filter(department__in=managed_depts)
            except Employee.DoesNotExist:
                return qs.none()
        return qs
