# Wisdom 01 — SOLID Principles in Django

> Use this file when: designing models, services, views, serializers, or any class/function that will grow over time.

---

## S — Single Responsibility

Every class or function does one thing. A view renders or returns data. A service computes business logic. A model defines structure and basic queries.

**Bad:**
```python
class PayslipView(APIView):
    def post(self, request):
        emp = Employee.objects.get(pk=request.data['employee_id'])
        gross = emp.position.base_salary + request.data['allowances']
        deductions = gross * Decimal('0.12')
        net = gross - deductions
        slip = Payslip.objects.create(employee=emp, gross_pay=gross, net_pay=net, ...)
        return Response(PayslipSerializer(slip).data)
```

**Good:**
```python
# services/payroll.py
def compute_payslip(employee, period, allowances):
    gross = employee.position.base_salary + allowances
    deductions = gross * Decimal('0.12')
    return Payslip.objects.create(
        employee=employee, period=period,
        gross_pay=gross, deductions=deductions, net_pay=gross - deductions
    )

# views.py
class PayslipView(APIView):
    def post(self, request):
        slip = compute_payslip(...)
        return Response(PayslipSerializer(slip).data)
```

---

## O — Open/Closed

Open for extension, closed for modification. Use inheritance or strategy pattern instead of editing existing working code.

```python
# Base leave validator — don't touch once stable
class LeaveValidator:
    def validate(self, request): ...

# Extend for each leave type
class AnnualLeaveValidator(LeaveValidator):
    def validate(self, request):
        super().validate(request)
        # annual-specific checks
```

---

## L — Liskov Substitution

Subclasses must be substitutable for their parent. If `LeaveValidator.validate()` returns a bool, every subclass must too.

- Never raise exceptions in a subclass where the parent returns a value.
- Never add required parameters a parent's callers don't know about.

---

## I — Interface Segregation

Django doesn't have interfaces but the principle applies: don't force a class to implement methods it doesn't need.

```python
# Bad: one fat mixin
class HRMixin(LoginRequiredMixin, PermissionMixin, AuditMixin, ExportMixin): ...

# Good: use only what the view needs
class LeaveApprovalView(LoginRequiredMixin, PermissionMixin, View): ...
class LeaveReportView(LoginRequiredMixin, ExportMixin, View): ...
```

---

## D — Dependency Inversion

Depend on abstractions, not concretions. Pass dependencies in; don't hardcode them.

```python
# Bad
class PayrollService:
    def run(self, period_id):
        period = PayrollPeriod.objects.get(pk=period_id)  # hardcoded ORM

# Good
class PayrollService:
    def run(self, period):  # caller provides the object
        ...
```

In Django views, use `get_object_or_404` and pass the queryset — never reach into the ORM inside a service.

---

## Applying SOLID to Django Layers

| Layer | Responsibility |
|---|---|
| `models.py` | Data shape, constraints, simple lookups |
| `services.py` | Business logic, multi-model operations |
| `serializers.py` | Input validation, output shaping |
| `views.py` | HTTP in/out, call services, return responses |
| `admin.py` | Admin UI registration only |

**Rule:** If a view method is more than ~15 lines, extract the logic into a service.
