from django.db import models
from django.contrib.auth import get_user_model
from departments.models import Department

User = get_user_model()

class Document(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Brouillon'),
        ('sent', 'Envoyé'),
        ('validated', 'Validé'),
        ('rejected', 'Rejeté'),
    ]
    
    TYPE_CHOICES = [
        ('excel', 'Excel'),
        ('word', 'Word'),
        ('pdf', 'PDF'),
        ('other', 'Autre'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    document_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='excel')
    file = models.FileField(upload_to='documents/')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='draft')
    
    # Relations
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='authored_documents')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='documents')
    recipient = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_documents')
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    # Données personnalisables pour les formulaires
    form_data = models.JSONField(default=dict, blank=True)
    
    def __str__(self):
        return f"{self.title} - {self.author.get_full_name()}"
    
    class Meta:
        ordering = ['-created_at']
        db_table = 'documents_document'

class DocumentVersion(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='versions')
    version_number = models.IntegerField(default=1)
    file = models.FileField(upload_to='documents/versions/')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    changes_summary = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-version_number']
        unique_together = ['document', 'version_number']

class DocumentComment(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']