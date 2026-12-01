from django.core.exceptions import PermissionDenied
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .agent import GeminiConfigurationError, GeminiServiceError
from .models import AIConversation
from .serializers import AIChatSerializer, AIMessageSerializer
from .services import AIRateLimitError, run_ai_message


class AIChatView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'ai'

    def post(self, request):
        serializer = AIChatSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            conversation, assistant, result = run_ai_message(request, serializer.validated_data)
        except (GeminiConfigurationError, GeminiServiceError) as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except AIRateLimitError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except PermissionDenied as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_403_FORBIDDEN)
        return Response({
            'conversation_id': conversation.id,
            'message': AIMessageSerializer(assistant).data,
            'recommendations': result.get('recommendations', []),
            'pending_action': result.get('pending_action', {}),
        })


class AIConversationView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, conversation_id):
        queryset = AIConversation.objects.filter(pk=conversation_id)
        if request.user.is_authenticated:
            queryset = queryset.filter(user=request.user)
        else:
            queryset = queryset.filter(user__isnull=True, session_key=request.query_params.get('session_key', ''))
        conversation = queryset.first()
        if not conversation:
            return Response({'detail': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response({'id': conversation.id, 'title': conversation.title, 'messages': AIMessageSerializer(conversation.messages.all(), many=True).data, 'pending_action': conversation.pending_action})
