# Wisdom 08 — Pragmatic Engineering

> Use this file when: making architectural decisions, deciding how much abstraction to add, reviewing your own code before committing, or evaluating tradeoffs.

---

## The Core Rule: Solve the Actual Problem

> "The best code is the code you don't write." — often attributed to Jeff Atwood

Before writing anything, ask:
1. Does Django already do this? (Check docs first.)
2. Is there a 10-line solution before a 100-line one?
3. Will this abstraction actually be reused, or am I guessing it will?

---

## YAGNI (You Aren't Gonna Need It)

Do not build for hypothetical future requirements.

| Temptation | Pragmatic alternative |
|---|---|
| "I'll add a plugin system in case we need it" | Add it when there's a second plugin |
| "I'll make this configurable" | Hardcode it until two callers need different values |
| "I'll add caching now" | Add caching when you measure a slow query |
| "I'll abstract the email sender" | Call `send_mail()` directly until you need two backends |

---

## DRY vs. Wrong Abstraction

DRY (Don't Repeat Yourself) is good. But the wrong abstraction is worse than repetition.

**Don't abstract just because two things look similar.** They may diverge. Three uses of similar logic is the threshold — not two.

```python
# Two payroll computations that look alike — wait, don't abstract yet
def compute_monthly_payslip(employee): ...
def compute_contract_payslip(employee): ...

# After a third type appears AND they share real logic — then extract
def compute_payslip(employee, strategy): ...
```

---

## Error Handling: Only at Boundaries

Don't add try/except everywhere. Handle errors at system boundaries:

- User form submission → validate in the form/serializer
- External API call → catch network errors at the call site
- File upload → validate in the view
- Internal service calls → let exceptions propagate (they indicate bugs, not expected states)

```python
# Good — handle at the boundary (view)
def post(self, request):
    form = PayrollForm(request.POST)
    if not form.is_valid():
        return render(request, 'payroll/run.html', {'form': form})
    try:
        result = process_payroll(form.cleaned_data['period'])
    except PayrollAlreadyProcessedError as e:
        messages.error(request, str(e))
        return redirect('payroll-run')
    messages.success(request, "Payroll processed.")
    return redirect('payroll-results', pk=result.pk)
```

---

## Measure Before Optimizing

Never optimize code you haven't profiled.

1. Make it work.
2. Make it correct (tests pass, edge cases handled).
3. Make it fast — only if it's actually slow.

For Django:
- Use `django-debug-toolbar` in development to see SQL queries per request.
- Add `select_related()` and `prefetch_related()` when you see N+1 queries.
- Add database indexes when `EXPLAIN` shows a sequential scan on a large table.
- Add caching only when profiling shows a bottleneck.

---

## Code Review Checklist (Self-Review)

Before committing, ask yourself:

- [ ] Does this code do exactly what the ticket asks — nothing more?
- [ ] Can I read this in 6 months without comments?
- [ ] Is every variable name honest about what it contains?
- [ ] Are there any magic numbers or hardcoded strings that should be constants?
- [ ] Is there dead code (unreachable branches, unused imports, commented-out blocks)?
- [ ] Does a test exist for the core behavior?
- [ ] Does an edge case exist that I haven't handled?

---

## Naming Conventions

Good names eliminate the need for comments.

| Thing | Convention | Example |
|---|---|---|
| Boolean variables | `is_`, `has_`, `can_` prefix | `is_active`, `has_pending_leave` |
| Functions returning bool | Same | `def is_payroll_processed()` |
| Functions doing something | Verb + noun | `def process_payroll()`, `def send_payslip()` |
| Functions returning data | Noun | `def get_active_employees()` |
| Django views | Noun + `View` | `EmployeeListView`, `PayslipCreateView` |
| Services | Verb phrase | `compute_net_pay`, `approve_leave_request` |

---

## Git Discipline

- One commit = one logical change. If the commit message needs "and", split it.
- Commit message format: `type: short description` (feat, fix, refactor, style, test, docs)
- Never commit: `.env`, `*.sqlite3`, `__pycache__/`, `media/` uploads.
- Branch per ticket: `feature/02-employee-models`, `fix/payslip-rounding-error`.

---

## When to Stop

A feature is done when:
1. The acceptance criteria in the ticket are met.
2. Happy path works end-to-end.
3. Known edge cases are handled or explicitly deferred.
4. A basic test covers the core behavior.

It is not done when it's "perfect" — perfect is the enemy of shipped.
