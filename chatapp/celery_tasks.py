# chatapp/tasks.py
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import Chat

@shared_task
def delete_old_chats():
    cutoff_date = timezone.now() - timedelta(days=30)
    old_chats = Chat.objects.filter(created_at__lt=cutoff_date)
    count = old_chats.count()
    old_chats.delete()
    return f"Deleted {count} old chats"
