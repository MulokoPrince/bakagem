import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.conversation_group_name = f'conversation_{self.conversation_id}'
        
        # Vérifier que l'utilisateur peut accéder à cette conversation
        user = self.scope["user"]
        if user.is_anonymous:
            await self.close()
            return
            
        can_access = await self.can_access_conversation(user, self.conversation_id)
        if not can_access:
            await self.close()
            return
        
        # Rejoindre le groupe de conversation
        await self.channel_layer.group_add(
            self.conversation_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Quitter le groupe de conversation
        await self.channel_layer.group_discard(
            self.conversation_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_content = text_data_json['message']
        
        user = self.scope["user"]
        
        # Sauvegarder le message dans la base de données
        message = await self.save_message(user, self.conversation_id, message_content)
        
        # Envoyer le message au groupe
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'chat_message',
                'message': {
                    'id': message.id,
                    'content': message.content,
                    'sender': {
                        'id': user.id,
                        'username': user.username,
                        'first_name': user.first_name,
                        'last_name': user.last_name
                    },
                    'created_at': message.created_at.isoformat()
                }
            }
        )
    
    async def chat_message(self, event):
        message = event['message']
        
        # Envoyer le message au WebSocket
        await self.send(text_data=json.dumps({
            'message': message
        }))
    
    @database_sync_to_async
    def can_access_conversation(self, user, conversation_id):
        try:
            conversation = Conversation.objects.get(id=conversation_id)
            return user.is_admin or user in conversation.participants.all()
        except Conversation.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_message(self, user, conversation_id, content):
        conversation = Conversation.objects.get(id=conversation_id)
        return Message.objects.create(
            conversation=conversation,
            sender=user,
            content=content
        )