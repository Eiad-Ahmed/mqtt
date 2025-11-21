from .celery import app as celery_app

# Some Celery invocations (older CLI versions) expect attribute named "celery"
celery = celery_app

__all__ = ('celery_app', 'celery')
