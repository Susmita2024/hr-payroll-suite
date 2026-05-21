from decimal import Decimal
import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.employee.models import Department, Employee, Position
from apps.leave.models import LeaveBalance, LeaveType
from apps.payroll.models import Payroll, PayrollPeriod, Payslip

User = get_user_model()

DEPARTMENTS = ['IT', 'HR', 'Finance']

POSITIONS = [
    {'title': 'Software Engineer', 'department': 'IT',      'base_salary': Decimal('75000.00')},
    {'title': 'Senior Developer',  'department': 'IT',      'base_salary': Decimal('95000.00')},
    {'title': 'HR Manager',        'department': 'HR',      'base_salary': Decimal('65000.00')},
    {'title': 'Finance Analyst',   'department': 'Finance', 'base_salary': Decimal('70000.00')},
    {'title': 'Payroll Admin',     'department': 'Finance', 'base_salary': Decimal('60000.00')},
]

EMPLOYEES_DATA = [
    {
        'username': 'john.smith', 'first_name': 'John', 'last_name': 'Smith',
        'email': 'john.smith@company.com', 'role': 'employee',
        'employee_id': 'EMP001', 'department': 'IT', 'position': 'Software Engineer',
        'salary_base': Decimal('75000.00'), 'hire_date': datetime.date(2022, 1, 15),
        'phone': '0412 345 001',
    },
    {
        'username': 'jane.doe', 'first_name': 'Jane', 'last_name': 'Doe',
        'email': 'jane.doe@company.com', 'role': 'hr_officer',
        'employee_id': 'EMP002', 'department': 'HR', 'position': 'HR Manager',
        'salary_base': Decimal('65000.00'), 'hire_date': datetime.date(2021, 3, 1),
        'phone': '0412 345 002',
    },
    {
        'username': 'michael.lee', 'first_name': 'Michael', 'last_name': 'Lee',
        'email': 'michael.lee@company.com', 'role': 'employee',
        'employee_id': 'EMP003', 'department': 'Finance', 'position': 'Finance Analyst',
        'salary_base': Decimal('70000.00'), 'hire_date': datetime.date(2023, 6, 10),
        'phone': '0412 345 003',
    },
    {
        'username': 'sara.chen', 'first_name': 'Sara', 'last_name': 'Chen',
        'email': 'sara.chen@company.com', 'role': 'manager',
        'employee_id': 'EMP004', 'department': 'IT', 'position': 'Senior Developer',
        'salary_base': Decimal('95000.00'), 'hire_date': datetime.date(2020, 9, 1),
        'phone': '0412 345 004',
    },
    {
        'username': 'david.kumar', 'first_name': 'David', 'last_name': 'Kumar',
        'email': 'david.kumar@company.com', 'role': 'payroll_admin',
        'employee_id': 'EMP005', 'department': 'Finance', 'position': 'Payroll Admin',
        'salary_base': Decimal('60000.00'), 'hire_date': datetime.date(2022, 11, 15),
        'phone': '0412 345 005',
    },
]

DEFAULT_PASSWORD = 'Pass1234!'


class Command(BaseCommand):
    help = 'Seed the database with 5 test employees, leave balances, and dummy payroll data.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding departments...')
        dept_map = self._seed_departments()

        self.stdout.write('Seeding positions...')
        pos_map = self._seed_positions(dept_map)

        self.stdout.write('Seeding employees...')
        employees = self._seed_employees(dept_map, pos_map)

        self.stdout.write('Seeding leave balances...')
        self._seed_leave_balances(employees)

        self.stdout.write('Seeding dummy payroll...')
        self._seed_payroll(employees)

        self.stdout.write(self.style.SUCCESS(
            f'Done. Created {len(employees)} employees with leave balances and payroll records.'
        ))

    def _seed_departments(self):
        dept_map = {}
        for name in DEPARTMENTS:
            dept, _ = Department.objects.get_or_create(name=name)
            dept_map[name] = dept
        return dept_map

    def _seed_positions(self, dept_map):
        pos_map = {}
        for p in POSITIONS:
            pos, _ = Position.objects.get_or_create(
                title=p['title'],
                department=dept_map[p['department']],
                defaults={'base_salary': p['base_salary']},
            )
            pos_map[p['title']] = pos
        return pos_map

    def _seed_employees(self, dept_map, pos_map):
        employees = []
        for data in EMPLOYEES_DATA:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': data['email'],
                    'role': data['role'],
                },
            )
            if created:
                user.set_password(DEFAULT_PASSWORD)
                user.save()

            emp, _ = Employee.objects.get_or_create(
                employee_id=data['employee_id'],
                defaults={
                    'user': user,
                    'department': dept_map[data['department']],
                    'position': pos_map[data['position']],
                    'salary_base': data['salary_base'],
                    'hire_date': data['hire_date'],
                    'phone': data['phone'],
                },
            )
            employees.append(emp)
            self.stdout.write(f'  {emp.employee_id}: {emp.user.get_full_name()}')
        return employees

    def _seed_leave_balances(self, employees):
        year = datetime.date.today().year
        leave_types = list(LeaveType.objects.all())
        for emp in employees:
            for lt in leave_types:
                LeaveBalance.objects.get_or_create(
                    employee=emp,
                    leave_type=lt,
                    year=year,
                    defaults={'allocated': lt.annual_quota, 'used': 0},
                )

    def _seed_payroll(self, employees):
        # Dummy payroll for April 2026
        period, _ = PayrollPeriod.objects.get_or_create(month=4, year=2026)

        for emp in employees:
            base = emp.salary_base
            # Simple monthly base = annual / 12
            monthly_base = (base / 12).quantize(Decimal('0.01'))
            allowances = (monthly_base * Decimal('0.10')).quantize(Decimal('0.01'))
            deductions = (monthly_base * Decimal('0.15')).quantize(Decimal('0.01'))
            gross = (monthly_base + allowances).quantize(Decimal('0.01'))
            net = (gross - deductions).quantize(Decimal('0.01'))

            Payslip.objects.get_or_create(
                employee=emp,
                period=period,
                defaults={
                    'basic_salary': monthly_base,
                    'allowances': allowances,
                    'deductions': deductions,
                    'gross_pay': gross,
                    'net_pay': net,
                },
            )

            Payroll.objects.get_or_create(
                employee=emp,
                year=2026,
                month=4,
                defaults={
                    'base_salary': monthly_base,
                    'deductions': deductions,
                    'net_salary': net,
                    'status': 'finalized',
                },
            )
