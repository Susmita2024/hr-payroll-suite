from datetime import date
from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase

from apps.employee.models import CustomUser, Department, Employee, Position
from apps.payroll.models import Payroll, PayrollPeriod, Payslip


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


def _make_period(month=1, year=2025, status='draft'):
    return PayrollPeriod.objects.create(month=month, year=year, status=status)


def _make_payroll(employee, year=2025, month=1, base_salary='5000.00', deductions='500.00'):
    return Payroll.objects.create(
        employee=employee,
        year=year,
        month=month,
        base_salary=Decimal(base_salary),
        deductions=Decimal(deductions),
    )


def _make_payslip(employee, period, basic_salary='5000.00', allowances='0.00',
                  deductions='0.00', gross_pay='5000.00', net_pay='5000.00'):
    return Payslip.objects.create(
        employee=employee,
        period=period,
        basic_salary=Decimal(basic_salary),
        allowances=Decimal(allowances),
        deductions=Decimal(deductions),
        gross_pay=Decimal(gross_pay),
        net_pay=Decimal(net_pay),
    )


class PayrollModelTest(TestCase):

    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Developer', department=self.dept, base_salary=Decimal('50000.00')
        )
        self.user = _make_user('emp_payroll')
        self.emp = _make_employee(self.user, 'E001', self.dept, self.pos)

    def test_str_includes_employee_year_and_month(self):
        p = _make_payroll(self.emp, year=2025, month=3)
        self.assertEqual(str(p), f'Payroll - {self.emp} (2025-03)')

    def test_str_zero_pads_single_digit_month(self):
        p = _make_payroll(self.emp, year=2025, month=1)
        self.assertIn('2025-01', str(p))

    def test_calculate_net_salary_returns_base_minus_deductions(self):
        p = _make_payroll(self.emp, base_salary='6000.00', deductions='600.00')
        self.assertEqual(p.calculate_net_salary(), Decimal('5400.00'))

    def test_save_auto_computes_net_salary(self):
        p = _make_payroll(self.emp, base_salary='4000.00', deductions='400.00')
        p.refresh_from_db()
        self.assertEqual(p.net_salary, Decimal('3600.00'))

    def test_net_salary_with_zero_deductions_equals_base_salary(self):
        p = _make_payroll(self.emp, base_salary='5000.00', deductions='0.00')
        self.assertEqual(p.net_salary, Decimal('5000.00'))

    def test_net_salary_updates_on_resave(self):
        p = _make_payroll(self.emp, base_salary='5000.00', deductions='500.00')
        p.deductions = Decimal('1000.00')
        p.save()
        p.refresh_from_db()
        self.assertEqual(p.net_salary, Decimal('4000.00'))

    def test_default_status_is_draft(self):
        p = _make_payroll(self.emp)
        self.assertEqual(p.status, 'draft')

    def test_all_status_choices_can_be_saved(self):
        for i, status in enumerate(['draft', 'finalized', 'paid']):
            user = _make_user(f'status_user_{i}')
            emp = _make_employee(user, f'E10{i}', self.dept, self.pos)
            p = Payroll.objects.create(
                employee=emp,
                year=2025,
                month=i + 1,
                base_salary=Decimal('5000.00'),
                deductions=Decimal('0.00'),
                status=status,
            )
            self.assertEqual(p.status, status)

    def test_default_deductions_is_zero(self):
        p = Payroll.objects.create(
            employee=self.emp,
            year=2025,
            month=2,
            base_salary=Decimal('5000.00'),
            net_salary=Decimal('5000.00'),
        )
        self.assertEqual(p.deductions, Decimal('0.00'))

    def test_default_pdf_file_is_empty_string(self):
        p = _make_payroll(self.emp)
        self.assertEqual(p.pdf_file, '')

    def test_unique_together_employee_year_month(self):
        _make_payroll(self.emp, year=2025, month=1)
        with self.assertRaises(IntegrityError):
            Payroll.objects.create(
                employee=self.emp,
                year=2025,
                month=1,
                base_salary=Decimal('5000.00'),
                deductions=Decimal('0.00'),
            )

    def test_different_months_same_employee_allowed(self):
        _make_payroll(self.emp, year=2025, month=1)
        p2 = _make_payroll(self.emp, year=2025, month=2)
        self.assertIsNotNone(p2.pk)

    def test_different_years_same_employee_allowed(self):
        _make_payroll(self.emp, year=2024, month=1)
        p2 = _make_payroll(self.emp, year=2025, month=1)
        self.assertIsNotNone(p2.pk)

    def test_different_employees_same_period_allowed(self):
        user2 = _make_user('emp2')
        emp2 = _make_employee(user2, 'E002', self.dept, self.pos)
        _make_payroll(self.emp, year=2025, month=1)
        p2 = _make_payroll(emp2, year=2025, month=1)
        self.assertIsNotNone(p2.pk)

    def test_payrolls_related_name_on_employee(self):
        _make_payroll(self.emp, year=2025, month=1)
        _make_payroll(self.emp, year=2025, month=2)
        self.assertEqual(self.emp.payrolls.count(), 2)

    def test_payrolls_cascade_delete_with_employee(self):
        p = _make_payroll(self.emp)
        p_id = p.pk
        self.user.delete()  # cascades to employee
        self.assertFalse(Payroll.objects.filter(pk=p_id).exists())

    def test_base_salary_stored_as_decimal(self):
        p = _make_payroll(self.emp, base_salary='4567.89')
        p.refresh_from_db()
        self.assertEqual(p.base_salary, Decimal('4567.89'))

    def test_deductions_stored_as_decimal(self):
        p = _make_payroll(self.emp, deductions='123.45')
        p.refresh_from_db()
        self.assertEqual(p.deductions, Decimal('123.45'))


class PayrollPeriodModelTest(TestCase):

    def test_str_includes_year_month_and_status(self):
        period = _make_period(month=3, year=2025, status='draft')
        self.assertEqual(str(period), '2025-03 (draft)')

    def test_str_zero_pads_single_digit_month(self):
        period = _make_period(month=6, year=2025)
        self.assertIn('2025-06', str(period))

    def test_default_status_is_draft(self):
        period = PayrollPeriod.objects.create(month=1, year=2025)
        self.assertEqual(period.status, 'draft')

    def test_all_status_choices_can_be_saved(self):
        for i, status in enumerate(['draft', 'processed', 'paid']):
            p = PayrollPeriod.objects.create(month=i + 1, year=2025, status=status)
            self.assertEqual(p.status, status)

    def test_unique_together_month_year(self):
        _make_period(month=1, year=2025)
        with self.assertRaises(IntegrityError):
            PayrollPeriod.objects.create(month=1, year=2025)

    def test_different_months_same_year_allowed(self):
        _make_period(month=1, year=2025)
        p2 = _make_period(month=2, year=2025)
        self.assertIsNotNone(p2.pk)

    def test_different_years_same_month_allowed(self):
        _make_period(month=1, year=2024)
        p2 = _make_period(month=1, year=2025)
        self.assertIsNotNone(p2.pk)


class PayslipModelTest(TestCase):

    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Developer', department=self.dept, base_salary=Decimal('50000.00')
        )
        self.user = _make_user('slip_user')
        self.emp = _make_employee(self.user, 'E001', self.dept, self.pos)
        self.period = _make_period(month=1, year=2025)

    def test_str_includes_employee_and_period(self):
        slip = _make_payslip(self.emp, self.period)
        self.assertIn(str(self.emp), str(slip))
        self.assertIn(str(self.period), str(slip))

    def test_unique_together_employee_period(self):
        _make_payslip(self.emp, self.period)
        with self.assertRaises(IntegrityError):
            Payslip.objects.create(
                employee=self.emp,
                period=self.period,
                basic_salary=Decimal('5000.00'),
                gross_pay=Decimal('5000.00'),
                net_pay=Decimal('5000.00'),
            )

    def test_same_employee_different_periods_allowed(self):
        period2 = _make_period(month=2, year=2025)
        _make_payslip(self.emp, self.period)
        slip2 = _make_payslip(self.emp, period2)
        self.assertIsNotNone(slip2.pk)

    def test_different_employees_same_period_allowed(self):
        user2 = _make_user('slip_user2')
        emp2 = _make_employee(user2, 'E002', self.dept, self.pos)
        _make_payslip(self.emp, self.period)
        slip2 = _make_payslip(emp2, self.period)
        self.assertIsNotNone(slip2.pk)

    def test_default_allowances_is_zero(self):
        slip = Payslip.objects.create(
            employee=self.emp,
            period=self.period,
            basic_salary=Decimal('5000.00'),
            gross_pay=Decimal('5000.00'),
            net_pay=Decimal('5000.00'),
        )
        self.assertEqual(slip.allowances, Decimal('0.00'))

    def test_default_deductions_is_zero(self):
        slip = Payslip.objects.create(
            employee=self.emp,
            period=self.period,
            basic_salary=Decimal('5000.00'),
            gross_pay=Decimal('5000.00'),
            net_pay=Decimal('5000.00'),
        )
        self.assertEqual(slip.deductions, Decimal('0.00'))

    def test_basic_salary_stored_as_decimal(self):
        slip = _make_payslip(self.emp, self.period, basic_salary='4567.89')
        slip.refresh_from_db()
        self.assertEqual(slip.basic_salary, Decimal('4567.89'))

    def test_gross_pay_stored_as_decimal(self):
        slip = _make_payslip(
            self.emp, self.period, basic_salary='5000.00',
            allowances='500.00', gross_pay='5500.00', net_pay='5500.00'
        )
        slip.refresh_from_db()
        self.assertEqual(slip.gross_pay, Decimal('5500.00'))

    def test_net_pay_stored_as_decimal(self):
        slip = _make_payslip(
            self.emp, self.period, basic_salary='5000.00',
            deductions='250.00', gross_pay='5000.00', net_pay='4750.00'
        )
        slip.refresh_from_db()
        self.assertEqual(slip.net_pay, Decimal('4750.00'))

    def test_payslips_related_name_on_employee(self):
        _make_payslip(self.emp, self.period)
        self.assertEqual(self.emp.payslips.count(), 1)

    def test_payslips_related_name_on_period(self):
        _make_payslip(self.emp, self.period)
        self.assertEqual(self.period.payslips.count(), 1)

    def test_payslips_cascade_delete_with_employee(self):
        slip = _make_payslip(self.emp, self.period)
        slip_id = slip.pk
        self.user.delete()  # cascades to employee
        self.assertFalse(Payslip.objects.filter(pk=slip_id).exists())

    def test_payslips_cascade_delete_with_period(self):
        slip = _make_payslip(self.emp, self.period)
        slip_id = slip.pk
        self.period.delete()
        self.assertFalse(Payslip.objects.filter(pk=slip_id).exists())
