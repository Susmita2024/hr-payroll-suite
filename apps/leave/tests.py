from datetime import date

from django.test import TestCase

from apps.employee.models import CustomUser, Department, Employee, Position
from apps.leave.models import LeaveBalance, LeaveType
from apps.leave.tasks import update_leave_balance


def _make_employee(employee_id, dept, pos):
    user = CustomUser.objects.create_user(
        username=employee_id,
        password='testpass',
    )
    return Employee.objects.create(
        user=user,
        employee_id=employee_id,
        department=dept,
        position=pos,
        hire_date=date.today(),
        status='active',
    )


class UpdateLeaveBalanceTaskTest(TestCase):
    def setUp(self):
        LeaveType.objects.all().delete()  # remove seed-migration data for clean isolation

        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Developer', department=self.dept, base_salary='50000.00'
        )
        self.emp1 = _make_employee('E001', self.dept, self.pos)
        self.emp2 = _make_employee('E002', self.dept, self.pos)

        self.annual = LeaveType.objects.create(name='Annual Leave', annual_quota=15)
        self.sick = LeaveType.objects.create(name='Sick Leave', annual_quota=10)

    def test_creates_balances_for_all_active_employees(self):
        result = update_leave_balance()

        current_year = date.today().year
        self.assertEqual(LeaveBalance.objects.filter(year=current_year).count(), 4)
        self.assertEqual(result['created'], 4)
        self.assertEqual(result['already_existed'], 0)

    def test_allocated_matches_leave_type_quota(self):
        update_leave_balance()

        current_year = date.today().year
        bal = LeaveBalance.objects.get(employee=self.emp1, leave_type=self.annual, year=current_year)
        self.assertEqual(bal.allocated, 15)
        self.assertEqual(bal.used, 0)

        bal_sick = LeaveBalance.objects.get(employee=self.emp1, leave_type=self.sick, year=current_year)
        self.assertEqual(bal_sick.allocated, 10)

    def test_idempotent_does_not_reset_used_days(self):
        update_leave_balance()

        current_year = date.today().year
        bal = LeaveBalance.objects.get(employee=self.emp1, leave_type=self.annual, year=current_year)
        bal.used = 5
        bal.save()

        result = update_leave_balance()

        bal.refresh_from_db()
        self.assertEqual(bal.used, 5, 'Running task again must not reset used days')
        self.assertEqual(result['created'], 0)
        self.assertEqual(result['already_existed'], 4)

    def test_inactive_employee_excluded(self):
        inactive_user = CustomUser.objects.create_user(username='E003', password='testpass')
        Employee.objects.create(
            user=inactive_user,
            employee_id='E003',
            department=self.dept,
            position=self.pos,
            hire_date=date.today(),
            status='inactive',
        )

        update_leave_balance()

        current_year = date.today().year
        self.assertFalse(
            LeaveBalance.objects.filter(
                employee__employee_id='E003', year=current_year
            ).exists()
        )
