from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.employee.models import CustomUser, Department, Employee, Position


def _make_user(username, **kwargs):
    return CustomUser.objects.create_user(username=username, password='testpass123', **kwargs)


def _make_employee(user, employee_id, dept, pos, **kwargs):
    return Employee.objects.create(
        user=user,
        employee_id=employee_id,
        department=dept,
        position=pos,
        hire_date=date(2023, 1, 15),
        **kwargs,
    )


class DepartmentModelTest(TestCase):

    def test_str_returns_name(self):
        dept = Department.objects.create(name='Engineering')
        self.assertEqual(str(dept), 'Engineering')

    def test_name_must_be_unique(self):
        Department.objects.create(name='Finance')
        with self.assertRaises(IntegrityError):
            Department.objects.create(name='Finance')

    def test_head_is_nullable_by_default(self):
        dept = Department.objects.create(name='HR')
        self.assertIsNone(dept.head)

    def test_head_set_null_when_employee_deleted(self):
        dept = Department.objects.create(name='IT')
        pos = Position.objects.create(title='Manager', department=dept, base_salary=Decimal('60000.00'))
        user = _make_user('dept_head_user')
        emp = _make_employee(user, 'E010', dept, pos)
        dept.head = emp
        dept.save()

        user.delete()  # cascades to employee via OneToOne
        dept.refresh_from_db()
        self.assertIsNone(dept.head)

    def test_headed_department_related_name(self):
        dept = Department.objects.create(name='Ops')
        pos = Position.objects.create(title='Lead', department=dept, base_salary=Decimal('55000.00'))
        user = _make_user('ops_head')
        emp = _make_employee(user, 'E011', dept, pos)
        dept.head = emp
        dept.save()
        self.assertEqual(emp.headed_department.first(), dept)


class PositionModelTest(TestCase):

    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')

    def test_str_includes_title_and_department(self):
        pos = Position.objects.create(
            title='Developer', department=self.dept, base_salary=Decimal('55000.00')
        )
        self.assertEqual(str(pos), 'Developer (Engineering)')

    def test_base_salary_stored_as_decimal(self):
        pos = Position.objects.create(
            title='Analyst', department=self.dept, base_salary=Decimal('45000.50')
        )
        pos.refresh_from_db()
        self.assertEqual(pos.base_salary, Decimal('45000.50'))

    def test_positions_cascade_delete_with_department(self):
        pos = Position.objects.create(
            title='Tester', department=self.dept, base_salary=Decimal('40000.00')
        )
        pos_id = pos.pk
        self.dept.delete()
        self.assertFalse(Position.objects.filter(pk=pos_id).exists())

    def test_positions_related_name_on_department(self):
        Position.objects.create(title='Dev', department=self.dept, base_salary=Decimal('50000.00'))
        Position.objects.create(title='Lead', department=self.dept, base_salary=Decimal('70000.00'))
        self.assertEqual(self.dept.positions.count(), 2)

    def test_multiple_departments_can_share_same_title(self):
        dept2 = Department.objects.create(name='Marketing')
        Position.objects.create(title='Analyst', department=self.dept, base_salary=Decimal('50000.00'))
        pos2 = Position.objects.create(title='Analyst', department=dept2, base_salary=Decimal('48000.00'))
        self.assertIsNotNone(pos2.pk)


class EmployeeModelTest(TestCase):

    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Developer', department=self.dept, base_salary=Decimal('50000.00')
        )
        self.user = _make_user('jdoe', first_name='John', last_name='Doe')
        self.emp = _make_employee(self.user, 'E001', self.dept, self.pos)

    def test_str_includes_full_name_and_employee_id(self):
        self.assertEqual(str(self.emp), 'John Doe (E001)')

    def test_str_with_no_full_name_shows_empty_name_and_id(self):
        # Employee.__str__ uses get_full_name() directly; no username fallback at this level.
        user2 = _make_user('janon')
        emp2 = _make_employee(user2, 'E002', self.dept, self.pos)
        self.assertEqual(str(emp2), ' (E002)')

    def test_is_active_true_for_active_status(self):
        self.assertTrue(self.emp.is_active)

    def test_is_active_false_for_inactive_status(self):
        user2 = _make_user('inactive_user')
        emp2 = _make_employee(user2, 'E002', self.dept, self.pos, status='inactive')
        self.assertFalse(emp2.is_active)

    def test_is_active_false_for_terminated_status(self):
        user3 = _make_user('term_user')
        emp3 = _make_employee(user3, 'E003', self.dept, self.pos, status='terminated')
        self.assertFalse(emp3.is_active)

    def test_employee_id_must_be_unique(self):
        user2 = _make_user('jsmith')
        with self.assertRaises(IntegrityError):
            _make_employee(user2, 'E001', self.dept, self.pos)

    def test_default_status_is_active(self):
        user2 = _make_user('default_status_user')
        emp2 = Employee.objects.create(
            user=user2,
            employee_id='E004',
            department=self.dept,
            position=self.pos,
            hire_date=date(2024, 3, 1),
        )
        self.assertEqual(emp2.status, 'active')

    def test_default_salary_base_is_zero(self):
        user2 = _make_user('zero_sal_user')
        emp2 = Employee.objects.create(
            user=user2,
            employee_id='E005',
            department=self.dept,
            position=self.pos,
            hire_date=date(2024, 3, 1),
        )
        self.assertEqual(emp2.salary_base, Decimal('0'))

    def test_meta_ordering_is_by_employee_id(self):
        self.assertEqual(Employee._meta.ordering, ['employee_id'])

    def test_ordering_ascending_by_employee_id(self):
        user2 = _make_user('buser')
        user3 = _make_user('cuser')
        _make_employee(user2, 'E003', self.dept, self.pos)
        _make_employee(user3, 'E002', self.dept, self.pos)
        ids = list(Employee.objects.values_list('employee_id', flat=True))
        self.assertEqual(ids, sorted(ids))

    def test_one_to_one_reverse_relation_to_user(self):
        self.assertEqual(self.user.employee_profile, self.emp)

    def test_department_set_null_when_department_deleted(self):
        dept2 = Department.objects.create(name='Temp Dept')
        pos2 = Position.objects.create(
            title='Temp', department=dept2, base_salary=Decimal('30000.00')
        )
        user2 = _make_user('emp_dept_null')
        emp2 = _make_employee(user2, 'E006', dept2, pos2)
        dept2.delete()
        emp2.refresh_from_db()
        self.assertIsNone(emp2.department)

    def test_invalid_status_fails_full_clean(self):
        user2 = _make_user('bad_status_user')
        emp = Employee(
            user=user2,
            employee_id='E007',
            department=self.dept,
            position=self.pos,
            hire_date=date.today(),
            status='on_leave',
        )
        with self.assertRaises(ValidationError):
            emp.full_clean()

    def test_valid_status_choices_pass_validation(self):
        for i, status in enumerate(['active', 'inactive', 'terminated']):
            user = _make_user(f'status_user_{i}')
            emp = Employee(
                user=user,
                employee_id=f'E10{i}',
                department=self.dept,
                position=self.pos,
                hire_date=date.today(),
                status=status,
            )
            try:
                emp.full_clean()
            except ValidationError as e:
                self.fail(f"full_clean() raised ValidationError for status='{status}': {e}")

    def test_hire_date_stored_correctly(self):
        self.emp.refresh_from_db()
        self.assertEqual(self.emp.hire_date, date(2023, 1, 15))

    def test_employees_related_name_on_department(self):
        self.assertIn(self.emp, self.dept.employees.all())

    def test_employees_related_name_on_position(self):
        self.assertIn(self.emp, self.pos.employees.all())
