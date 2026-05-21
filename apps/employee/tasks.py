from celery import shared_task


@shared_task
def sample_task(message='Hello from Celery!'):
    """Smoke-test task — queue this to verify the worker is running."""
    return message
