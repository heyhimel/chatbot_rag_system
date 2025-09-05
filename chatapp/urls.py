from django.urls import path
from .views import ChatHistoryView, ChatMessageView, KnowledgeDocumentCreateView

urlpatterns = [
    path('chat-history/', ChatHistoryView.as_view(), name='chat_history'),
    path('chat/', ChatMessageView.as_view(), name='chat'),
    path('ingest/', KnowledgeDocumentCreateView.as_view(), name='ingest_document')
]
