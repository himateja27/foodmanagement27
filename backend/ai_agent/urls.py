from django.urls import path

from .views import AIChatView, AIConversationView

urlpatterns = [
    path('chat/', AIChatView.as_view(), name='ai-chat'),
    path('conversations/<int:conversation_id>/', AIConversationView.as_view(), name='ai-conversation'),
]
