from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Conversation, Message, MessageReadStatus
from .serializers import ConversationSerializer, MessageSerializer, MessageCreateSerializer

class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            # L'admin voit toutes les conversations
            return Conversation.objects.filter(is_active=True)
        else:
            # Les utilisateurs normaux voient leurs conversations
            return Conversation.objects.filter(
                participants=user,
                is_active=True
            ).distinct()

class MessageListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        conversation_id = self.kwargs['conversation_id']
        conversation = get_object_or_404(Conversation, id=conversation_id)
        
        # Vérifier que l'utilisateur peut accéder à cette conversation
        user = self.request.user
        if not user.is_admin and user not in conversation.participants.all():
            return Message.objects.none()
        
        return Message.objects.filter(conversation=conversation)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MessageCreateSerializer
        return MessageSerializer
    
    def perform_create(self, serializer):
        conversation_id = self.kwargs['conversation_id']
        conversation = get_object_or_404(Conversation, id=conversation_id)
        
        message = serializer.save(
            conversation=conversation,
            sender=self.request.user
        )
        
        # Envoyer notification WebSocket
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'conversation_{conversation.id}',
            {
                'type': 'chat_message',
                'message': MessageSerializer(message).data
            }
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_conversation(request):
    """
    Créer une nouvelle conversation
    """
    conversation_type = request.data.get('type', 'direct')
    participant_ids = request.data.get('participants', [])
    department_id = request.data.get('department')
    title = request.data.get('title', '')
    
    conversation = Conversation.objects.create(
        title=title,
        conversation_type=conversation_type,
        department_id=department_id if department_id else None
    )
    
    # Ajouter les participants
    participants = [request.user]  # L'utilisateur qui crée est toujours participant
    
    if conversation_type == 'admin':
        # Ajouter tous les admins
        from accounts.models import User
        admin_users = User.objects.filter(role='admin')
        participants.extend(admin_users)
    elif participant_ids:
        from accounts.models import User
        additional_participants = User.objects.filter(id__in=participant_ids)
        participants.extend(additional_participants)
    
    conversation.participants.set(participants)
    
    return Response({
        'conversation': ConversationSerializer(conversation, context={'request': request}).data,
        'message': 'Conversation créée avec succès'
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_as_read(request, conversation_id):
    """
    Marquer tous les messages d'une conversation comme lus
    """
    conversation = get_object_or_404(Conversation, id=conversation_id)
    
    # Vérifier les permissions
    user = request.user
    if not user.is_admin and user not in conversation.participants.all():
        return Response({'error': 'Permission refusée'}, status=status.HTTP_403_FORBIDDEN)
    
    # Marquer comme lus tous les messages non lus de cette conversation
    unread_messages = Message.objects.filter(
        conversation=conversation,
        is_read=False
    ).exclude(sender=user)
    
    for message in unread_messages:
        MessageReadStatus.objects.get_or_create(
            message=message,
            user=user
        )
        message.is_read = True
        message.save()
    
    return Response({'message': 'Messages marqués comme lus'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def unread_messages_count(request):
    """
    Obtenir le nombre de messages non lus pour l'utilisateur
    """
    user = request.user
    
    if user.is_admin:
        unread_count = Message.objects.filter(
            is_read=False
        ).exclude(sender=user).count()
    else:
        unread_count = Message.objects.filter(
            conversation__participants=user,
            is_read=False
        ).exclude(sender=user).count()
    
    return Response({'unread_count': unread_count})