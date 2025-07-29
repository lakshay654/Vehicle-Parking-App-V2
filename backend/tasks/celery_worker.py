from celery import Celery
from celery.schedules import crontab, schedule

def make_celery(app):
    celery = Celery(
        app.import_name,

        backend='redis://localhost:6380/2',
        broker='redis://localhost:6380/3', 
        include=[
            'backend.tasks.daily_reminder',
            'backend.tasks.monthly_report',
            'backend.tasks.export_csv'
        ]
    )

    celery.conf.update(app.config)


    celery.conf.update(
        timezone='Asia/Kolkata',
        enable_utc=True,
    )

    celery.conf.beat_schedule = {
        'send-daily-reminders': {
            'task': 'backend.tasks.daily_reminder.send_daily_reminders',
            'schedule': crontab(minute=30, hour=18)
        },
        'send-monthly-reports': {
            'task': 'backend.tasks.monthly_report.send_monthly_reports',
            'schedule': crontab(minute=30, hour=18, day_of_month=1)
        },
    }

    # celery.conf.beat_schedule = {
    #     'send-daily-reminders': {
    #         'task': 'backend.tasks.daily_reminder.send_daily_reminders',
    #         'schedule': schedule(30.0)  # Every 30 seconds for testing
    #     },
    #     'send-monthly-reports': {
    #         'task': 'backend.tasks.monthly_report.send_monthly_reports',
    #         'schedule': schedule(60.0)  # Every 60 seconds for testing
    #     },
    # }

    TaskBase = celery.Task
    class ContextTask(TaskBase):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return TaskBase.__call__(self, *args, **kwargs)
    celery.Task = ContextTask
    return celery