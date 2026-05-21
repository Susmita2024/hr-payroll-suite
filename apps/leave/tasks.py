import logging
from datetime import date

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task
def update_leave_balance():
    from apps.employee.models import Employee
    from apps.leave.models import LeaveBalance, LeaveType

    logger.info('Starting monthly leave balance update')

    current_year = date.today().year
    employees = Employee.objects.filter(status='active')
    leave_types = LeaveType.objects.all()

    updated = 0
    created = 0

    for emp in employees:
        for lt in leave_types:
            balance, is_new = LeaveBalance.objects.get_or_create(
                employee=emp,
                leave_type=lt,
                year=current_year,
                defaults={'allocated': lt.annual_quota, 'used': 0},
            )
            if is_new:
                created += 1
                logger.info(
                    'Created leave balance for %s — %s (%d): %d days allocated',
                    emp.employee_id, lt.name, current_year, lt.annual_quota,
                )
            else:
                updated += 1
                logger.info(
                    'Leave balance already exists for %s — %s (%d)',
                    emp.employee_id, lt.name, current_year,
                )

    logger.info(
        'Leave balance update completed: %d created, %d already existed',
        created, updated,
    )
    return {'created': created, 'already_existed': updated}
