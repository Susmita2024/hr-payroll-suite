from rest_framework.permissions import BasePermission

_MSG = 'You do not have permission to perform this action.'


class IsHROrPayrollAdmin(BasePermission):
    """HR officers and payroll admins."""
    message = _MSG

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ('hr_officer', 'payroll_admin')
        )


class IsManagerOrHR(BasePermission):
    """Managers and HR officers."""
    message = _MSG

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ('manager', 'hr_officer')
        )


class IsPayrollAdmin(BasePermission):
    """Payroll admins only."""
    message = _MSG

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'payroll_admin'
        )


class IsAnyRole(BasePermission):
    """Any authenticated user with a recognised role."""
    message = _MSG
    _ROLES = frozenset({'employee', 'manager', 'hr_officer', 'payroll_admin'})

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in self._ROLES
        )
