from django.db import models
from django.contrib.auth import get_user_model
from departments.models import Department

User = get_user_model()

class Conversation(models.Model):
    TYPE_CHOICES = [
        ('direct', 'Direct'),
        ('department', 'Département'),
        ('admin', 'Administrateur'),
    ]
    
    title = models.CharField(max_length=200, blank=True)
    conversation_type = models.CharField(max_length=15, choices=TYPE_CHOICES, default='direct')
    participants = models.ManyToManyField(User, related_name='conversations')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        if self.title:
            return self.title
        return f"Conversation {self.id} - {self.get_conversation_type_display()}"
    
    class Meta:
        ordering = ['-updated_at']

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    attachment = models.FileField(upload_to='messages/attachments/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Message de {self.sender.get_full_name()} - {self.created_at}"
    
    class Meta:
        ordering = ['created_at']

class MessageReadStatus(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='read_statuses')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    read_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['message', 'user']