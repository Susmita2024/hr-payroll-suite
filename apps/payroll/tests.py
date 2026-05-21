from datetime import date
from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from apps.employee.models import CustomUser, Department, Employee, Position
from apps.payroll.models import Payroll


def _make_user(username, role='employee', password='testpass'):
    return CustomUser.objects.create_user(username=username, password=password, role=role)


def _make_employee(dept, pos, employee_id='E001', user=None):
    if user is None:
        user = _make_user(employee_id)
    return Employee.objects.create(
        user=user,
        employee_id=employee_id,
        department=dept,
        position=pos,
        hire_date=date.today(),
        status='active',
    )


def _make_draft_payroll(employee):
    return Payroll.objects.create(
        employee=employee,
        year=2026,
        month=1,
        base_salary=Decimal('5000.00'),
        deductions=Decimal('0.00'),
        status='draft',
    )


class FinalizePayrollViewTest(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(name='Engineering')
        self.pos = Position.objects.create(
            title='Developer', department=self.dept, base_salary='50000.00'
        )
        self.admin = _make_user('admin', role='payroll_admin')
        self.emp = _make_employee(self.dept, self.pos, employee_id='E001')
        self.payroll = _make_draft_payroll(self.emp)
        self.client.login(username='admin', password='testpass')

    def _url(self):
        return reverse('payroll-finalize', kwargs={'payroll_id': self.payroll.id})

    @patch('apps.payroll.tasks.generate_payslip_pdf.delay')
    def test_finalize_sets_status_to_finalized(self, mock_delay):
        self.client.post(self._url())

        self.payroll.refresh_from_db()
        self.assertEqual(self.payroll.status, 'finalized')
        mock_delay.assert_called_once_with(self.payroll.id)

    @patch('apps.payroll.tasks.generate_payslip_pdf.delay', side_effect=RuntimeError('Celery error'))
    def test_rollback_on_error_preserves_draft_status(self, mock_delay):
        with self.assertRaises(RuntimeError):
            self.client.post(self._url())

        self.payroll.refresh_from_db()
        self.assertEqual(
            self.payroll.status, 'draft',
            'Transaction must roll back — status must remain draft after error',
        )

    def test_no_partial_update_without_pdf_task(self):
        """Save succeeds but if pdf task raises, the whole transaction rolls back."""
        with patch('apps.payroll.tasks.generate_payslip_pdf.delay', side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.client.post(self._url())

        self.payroll.refresh_from_db()
        self.assertNotEqual(self.payroll.status, 'finalized')

    def test_unauthenticated_redirected(self):
        self.client.logout()
        response = self.client.post(self._url())
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_wrong_role_gets_403(self):
        other_user = _make_user('employee_user', role='employee')
        self.client.login(username='employee_user', password='testpass')
        response = self.client.post(self._url())
        self.assertEqual(response.status_code, 403)
