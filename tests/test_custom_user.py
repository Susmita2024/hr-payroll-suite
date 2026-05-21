from django.test import TestCase
from django.core.exceptions import ValidationError

from apps.employee.models import CustomUser


class CustomUserModelTest(TestCase):

    def test_create_user_with_all_roles(self):
        roles = ['employee', 'manager', 'hr_officer', 'payroll_admin']
        for i, role in enumerate(roles):
            user = CustomUser.objects.create_user(
                username=f'user_{role}',
                password='testpass123',
                role=role,
            )
            self.assertEqual(user.role, role)
            self.assertTrue(user.check_password('testpass123'))

    def test_unique_username(self):
        CustomUser.objects.create_user(username='john', password='pass')
        with self.assertRaises(Exception):
            CustomUser.objects.create_user(username='john', password='pass')

    def test_str_method(self):
        user_with_name = CustomUser.objects.create_user(
            username='janedoe',
            password='testpass123',
            first_name='Jane',
            last_name='Doe',
        )
        self.assertEqual(str(user_with_name), 'Jane Doe')

        user_no_name = CustomUser.objects.create_user(
            username='noname_user',
            password='testpass123',
        )
        self.assertEqual(str(user_no_name), 'noname_user')

    def test_role_choices_validation(self):
        user = CustomUser(username='badrole', role='invalid_role')
        user.set_password('testpass123')
        with self.assertRaises(ValidationError):
            user.full_clean()
