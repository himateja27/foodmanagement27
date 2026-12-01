from datetime import timedelta

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from .agent import FoodHubAgent, GeminiConfigurationError
from .models import AIConversation, AIMessage
from .tools import AITools


class AIRateLimitError(Exception):
    pass


@transaction.atomic
def run_ai_message(request, validated_data):
    user = request.user if request.user.is_authenticated else None
    session_key = validated_data.get('session_key', '')
    conversation_id = validated_data.get('conversation_id')
    if user:
        conversation = AIConversation.objects.filter(pk=conversation_id, user=user).first() if conversation_id else AIConversation(user=user)
    else:
        if not session_key:
            raise PermissionDenied('A session key is required for public chat.')
        conversation = AIConversation.objects.filter(pk=conversation_id, session_key=session_key, user__isnull=True).first() if conversation_id else AIConversation(session_key=session_key)
    if conversation is None:
        raise PermissionDenied('Conversation not found.')
    if conversation_id is None:
        conversation.title = validated_data['message'][:80]
        conversation.save()

    since = timezone.now() - timedelta(days=1)
    daily_messages = AIMessage.objects.filter(conversation__user=user, role=AIMessage.Role.USER, created_at__gte=since).count() if user else AIMessage.objects.filter(conversation__session_key=session_key, role=AIMessage.Role.USER, created_at__gte=since).count()
    if daily_messages >= settings.AI_MAX_MESSAGES_PER_DAY:
        raise AIRateLimitError('Daily AI message limit reached. Please try again tomorrow.')

    message = validated_data['message'].strip()
    AIMessage.objects.create(conversation=conversation, role=AIMessage.Role.USER, content=message)
    if validated_data.get('cancel_action'):
        conversation.pending_action = {}
        conversation.save(update_fields=['pending_action', 'updated_at'])
        result = {'message': 'Cart action cancelled. Nothing was changed.', 'recommendations': [], 'pending_action': {}}
    elif validated_data.get('confirm_action') and conversation.pending_action:
        confirmed = AITools(user).confirm_add_to_cart(conversation.pending_action)
        if confirmed.get('authentication_required'):
            result = {'message': 'Please log in before confirming this cart action.', 'recommendations': [], 'pending_action': conversation.pending_action}
        else:
            conversation.pending_action = {}
            conversation.save(update_fields=['pending_action', 'updated_at'])
            result = {'message': f"Added the confirmed food to your cart. Your updated total is ₹{confirmed.get('total')}." if not confirmed.get('error') else confirmed['error'], 'recommendations': [], 'pending_action': {}}
    elif validated_data.get('confirm_action'):
        result = {'message': 'There is no cart action waiting for confirmation.', 'recommendations': [], 'pending_action': {}}
    else:
        history = list(conversation.messages.exclude(role=AIMessage.Role.USER, content=message)[:12].values_list('role', 'content'))
        result = FoodHubAgent(user).run(message, history)
        conversation.pending_action = result.get('pending_action') or {}
        conversation.save(update_fields=['pending_action', 'updated_at'])
    assistant = AIMessage.objects.create(conversation=conversation, role=AIMessage.Role.ASSISTANT, content=result['message'], recommendations=result.get('recommendations', []))
    return conversation, assistant, result
