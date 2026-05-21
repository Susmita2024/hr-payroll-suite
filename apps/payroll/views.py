import calendar
import logging
from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from rest_framework import viewsets

from apps.employee.decorators import role_required
from apps.employee.models import Employee
from apps.employee.permissions import IsAnyRole, IsPayrollAdmin
from .models import Payroll, PayrollPeriod, Payslip
from .serializers import PayrollPeriodSerializer, PayslipSerializer

logger = logging.getLogger(__name__)


@login_required
@role_required('payroll_admin')
def payroll_dashboard_view(request):
    periods = PayrollPeriod.objects.order_by('-year', '-month')[:5]
    payslips = Payslip.objects.select_related('employee__user', 'period').order_by(
        '-period__year', '-period__month'
    )[:20]
    return render(request, 'payroll/payroll_dashboard.html', {
        'periods': periods,
        'payslips': payslips,
    })


@role_required('payroll_admin')
def generate_payroll_view(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'generate')
        try:
            year = int(request.POST.get('year', 0))
            month = int(request.POST.get('month', 0))
        except (ValueError, TypeError):
            messages.error(request, "Invalid month or year.")
            return redirect('payroll-generate')

        if not (1 <= month <= 12 and year >= 2000):
            messages.error(request, "Invalid month or year.")
            return redirect('payroll-generate')

        month_label = f"{calendar.month_name[month]} {year}"

        if action == 'generate':
            employees = Employee.objects.filter(status='active')
            if not employees.exists():
                messages.warning(request, "No active employees found.")
                return redirect('payroll-generate')

            created_count = 0
            skipped_count = 0
            for emp in employees:
                _, created = Payroll.objects.get_or_create(
                    employee=emp,
                    year=year,
                    month=month,
                    defaults={
                        'base_salary': emp.salary_base,
                        'deductions': 0,
                        'status': 'draft',
                    },
                )
                if created:
                    created_count += 1
                else:
                    skipped_count += 1

            if created_count:
                messages.success(request, f"Generated {created_count} draft payroll record(s) for {month_label}.")
            if skipped_count:
                messages.info(request, f"Skipped {skipped_count} record(s) — already exist for {month_label}.")

        elif action == 'finalize':
            updated = Payroll.objects.filter(year=year, month=month, status='draft').update(status='finalized')
            if updated:
                messages.success(request, f"Finalized {updated} payroll record(s) for {month_label}.")
            else:
                messages.info(request, f"No draft records found for {month_label}.")

        return redirect('payroll-generate')

    # GET — build context
    all_payrolls = list(
        Payroll.objects
        .select_related('employee__user')
        .order_by('-year', '-month', 'employee__user__last_name')
    )

    # Build per-period summary
    period_map = {}
    for p in all_payrolls:
        key = (p.year, p.month)
        if key not in period_map:
            period_map[key] = {'year': p.year, 'month': p.month, 'count': 0, 'total': 0.0, 'statuses': set()}
        period_map[key]['count'] += 1
        period_map[key]['total'] += float(p.net_salary)
        period_map[key]['statuses'].add(p.status)

    periods_summary = []
    for (y, m), data in sorted(period_map.items(), reverse=True):
        statuses = data['statuses']
        if statuses <= {'paid'}:
            overall = 'paid'
        elif 'draft' in statuses:
            overall = 'draft'
        else:
            overall = 'finalized'
        periods_summary.append({
            'year': y,
            'month': m,
            'month_name': calendar.month_name[m],
            'count': data['count'],
            'total': data['total'],
            'status': overall,
            'can_finalize': 'draft' in statuses,
        })

    now = datetime.now()
    months = [(i, calendar.month_name[i]) for i in range(1, 13)]
    years = list(range(now.year - 1, now.year + 3))

    return render(request, 'payroll/generate_payroll.html', {
        'all_payrolls': all_payrolls,
        'periods_summary': periods_summary,
        'months': months,
        'years': years,
        'current_year': now.year,
        'current_month': now.month,
    })


@role_required('payroll_admin')
@transaction.atomic
def finalize_payroll_view(request, payroll_id):
    try:
        logger.info(f'Finalizing payroll {payroll_id}')
        payroll = Payroll.objects.get(id=payroll_id)
        payroll.status = 'finalized'
        payroll.save()

        from apps.payroll.tasks import generate_payslip_pdf
        generate_payslip_pdf.delay(payroll.id)

        logger.info(f'Payroll {payroll_id} finalized successfully')
        messages.success(request, f'Payroll #{payroll_id} finalized successfully.')
        return redirect('payroll-generate')
    except Exception as e:
        logger.error(f'Error finalizing payroll {payroll_id}: {str(e)}')
        raise


class PayrollPeriodViewSet(viewsets.ModelViewSet):
    queryset = PayrollPeriod.objects.all()
    serializer_class = PayrollPeriodSerializer
    permission_classes = [IsPayrollAdmin]


class PayslipViewSet(viewsets.ModelViewSet):
    serializer_class = PayslipSerializer
    permission_classes = [IsAnyRole]

    def get_queryset(self):
        user = self.request.user
        qs = Payslip.objects.select_related('employee', 'period').all()
        if user.role == 'payroll_admin':
            return qs
        # Other roles see only their own payslips
        try:
            return qs.filter(employee=user.employee_profile)
        except Exception:
            return qs.none()
