import os
from celery import Celery

# set the default django setting module
os.environ.setdefault('DJANGO_SETTINGS_MODULE','rag_chatbot.settings')

# create a celery application
app = Celery('rag_chatbot')

# # Load task settings from Django settings using CELERY_ prefix
app.config_from_object('django.conf:settings', namespace='CELERY')

# Autodiscover tasks from all registered Django apps
app.autodiscover_tasks()