from datetime import date
from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase

from apps.employee.models import CustomUser, Department, Employee, Position
from apps.leave.models import LeaveBalance, LeaveRequest, LeaveType


def _make_user(username):
    return CustomUser.objects.create_user(username=username, password='testpass123')


def _make_employee(user, employee_id, dept, pos):
    return Employee.objects.create(
        user=user,
        employee_id=employee_id,
        department=dept,
        position=pos,
        hire_date=date(2023, 1, 1),
    )


class LeaveTypeModelTest(TestCase):

    def test_str_returns_name(self):
        lt = LeaveType.objects.create(name='Annual Leave', annual_quota=15)
        self.assertEqual(str(lt), 'Annual Leave')

    def test_name_must_be_unique(self):
        LeaveType.objects.create(name='Sick Leave', annual_quota=10)
        with self.assertRaises(IntegrityError):
            LeaveType.objects.create(name='Sick Leave', annual_quota=5)

    def test_annual_quota_stored_correctly(self):
        lt = LeaveType.objects.create(name='Maternity Leave', annual_quota=90)
        lt.refresh_from_db()
        self.assertEqual(lt.annual_quota, 90)

    def test_annual_quota_must_be_positive_integer(self):
        lt = LeaveType.objects.create(name='Casual Leave', annual_quota=7)
        self.assertIsInstance(lt.annual_quota, int)
        self.assertGreater(lt.annual_quota, 0)


class LeaveRequestModelTest(TestCase):

    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Dev', department=self.dept, base_salary=Decimal('50000.00')
        )
        self.user = _make_user('emp_user')
        self.emp = _make_employee(self.user, 'E001', self.dept, self.pos)
        self.leave_type = LeaveType.objects.create(name='Annual Leave', annual_quota=15)

    def test_str_includes_employee_leave_type_and_dates(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 6, 1),
            end_date=date(2025, 6, 5),
        )
        result = str(lr)
        self.assertIn('Annual Leave', result)
        self.assertIn('2025-06-01', result)
        self.assertIn('2025-06-05', result)

    def test_default_status_is_pending(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 7, 1),
            end_date=date(2025, 7, 3),
        )
        self.assertEqual(lr.status, 'pending')

    def test_duration_days_single_day(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 8, 1),
            end_date=date(2025, 8, 1),
        )
        self.assertEqual(lr.duration_days(), 1)

    def test_duration_days_multi_day(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 8, 1),
            end_date=date(2025, 8, 5),
        )
        self.assertEqual(lr.duration_days(), 5)

    def test_duration_days_week_span(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 9, 1),
            end_date=date(2025, 9, 7),
        )
        self.assertEqual(lr.duration_days(), 7)

    def test_approved_by_is_nullable_by_default(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 10, 1),
            end_date=date(2025, 10, 2),
        )
        self.assertIsNone(lr.approved_by)

    def test_approved_by_can_be_set_to_another_employee(self):
        approver_user = _make_user('manager_user')
        approver = _make_employee(approver_user, 'E002', self.dept, self.pos)
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 10, 5),
            end_date=date(2025, 10, 6),
            status='approved',
            approved_by=approver,
        )
        self.assertEqual(lr.approved_by, approver)

    def test_approved_by_set_null_when_approver_deleted(self):
        approver_user = _make_user('approver_to_delete')
        approver = _make_employee(approver_user, 'E003', self.dept, self.pos)
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 11, 1),
            end_date=date(2025, 11, 2),
            approved_by=approver,
        )
        approver_user.delete()  # cascades to approver Employee
        lr.refresh_from_db()
        self.assertIsNone(lr.approved_by)

    def test_reason_can_be_blank(self):
        lr = LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 12, 1),
            end_date=date(2025, 12, 2),
            reason='',
        )
        self.assertEqual(lr.reason, '')

    def test_meta_ordering_is_by_applied_date_descending(self):
        self.assertEqual(LeaveRequest._meta.ordering, ['-applied_date'])

    def test_leave_requests_related_name_on_employee(self):
        LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 3, 1),
            end_date=date(2025, 3, 2),
        )
        LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 4, 1),
            end_date=date(2025, 4, 2),
        )
        self.assertEqual(self.emp.leave_requests.count(), 2)

    def test_leave_requests_related_name_on_leave_type(self):
        LeaveRequest.objects.create(
            employee=self.emp,
            leave_type=self.leave_type,
            start_date=date(2025, 5, 1),
            end_date=date(2025, 5, 2),
        )
        self.assertEqual(self.leave_type.leave_requests.count(), 1)

    def test_all_valid_status_choices_can_be_saved(self):
        for i, status in enumerate(['pending', 'approved', 'rejected', 'cancelled']):
            lr = LeaveRequest.objects.create(
                employee=self.emp,
                leave_type=self.leave_type,
                start_date=date(2025, 1, i + 1),
                end_date=date(2025, 1, i + 1),
                status=status,
            )
            self.assertEqual(lr.status, status)


class LeaveBalanceModelTest(TestCase):

    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Dev', department=self.dept, base_salary=Decimal('50000.00')
        )
        self.user = _make_user('balance_user')
        self.emp = _make_employee(self.user, 'E001', self.dept, self.pos)
        self.leave_type = LeaveType.objects.create(name='Annual Leave', annual_quota=15)

    def test_str_includes_employee_leave_type_and_year(self):
        lb = LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=0
        )
        result = str(lb)
        self.assertIn('2025', result)
        self.assertIn('Annual Leave', result)

    def test_remaining_property_calculates_correctly(self):
        lb = LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=5
        )
        self.assertEqual(lb.remaining, 10)

    def test_remaining_is_zero_when_fully_used(self):
        lb = LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=10, used=10
        )
        self.assertEqual(lb.remaining, 0)

    def test_remaining_equals_allocated_when_none_used(self):
        lb = LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=0
        )
        self.assertEqual(lb.remaining, 15)

    def test_unique_together_employee_leave_type_year(self):
        LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=0
        )
        with self.assertRaises(IntegrityError):
            LeaveBalance.objects.create(
                employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=0
            )

    def test_same_employee_different_years_allowed(self):
        LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2024, allocated=15, used=0
        )
        LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=0
        )
        self.assertEqual(LeaveBalance.objects.filter(employee=self.emp).count(), 2)

    def test_same_year_different_leave_types_allowed(self):
        sick = LeaveType.objects.create(name='Sick Leave', annual_quota=10)
        LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=0
        )
        LeaveBalance.objects.create(
            employee=self.emp, leave_type=sick, year=2025, allocated=10, used=0
        )
        self.assertEqual(LeaveBalance.objects.filter(employee=self.emp, year=2025).count(), 2)

    def test_default_used_is_zero(self):
        lb = LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2026, allocated=15
        )
        self.assertEqual(lb.used, 0)

    def test_leave_balances_related_name_on_employee(self):
        LeaveBalance.objects.create(
            employee=self.emp, leave_type=self.leave_type, year=2025, allocated=15, used=3
        )
        self.assertEqual(self.emp.leave_balances.count(), 1)
