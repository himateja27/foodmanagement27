from rest_framework import serializers

from .models import AIMessage


class AIChatSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=1000, trim_whitespace=True)
    conversation_id = serializers.IntegerField(required=False)
    session_key = serializers.CharField(max_length=64, required=False, allow_blank=True)
    confirm_action = serializers.BooleanField(default=False)
    cancel_action = serializers.BooleanField(default=False)

    def validate(self, attrs):
        if not attrs['message']:
            raise serializers.ValidationError({'message': 'Message is required.'})
        if attrs.get('confirm_action') and attrs.get('cancel_action'):
            raise serializers.ValidationError('Choose either confirmation or cancellation.')
        return attrs


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        fields = ('id', 'role', 'content', 'recommendations', 'created_at')
        read_only_fields = fields
