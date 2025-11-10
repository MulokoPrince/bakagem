from rest_framework import serializers
from .models import Document, DocumentVersion, DocumentComment
from accounts.serializers import UserSerializer

class DocumentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)
    
    class Meta:
        model = Document
        fields = [
            'id', 'title', 'description', 'document_type', 'file', 'status',
            'author', 'department', 'recipient', 'created_at', 'updated_at',
            'sent_at', 'form_data'
        ]
        read_only_fields = ['id', 'author', 'created_at', 'updated_at', 'sent_at']

class DocumentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['title', 'description', 'document_type', 'file', 'form_data']

class DocumentVersionSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = DocumentVersion
        fields = ['id', 'version_number', 'file', 'created_by', 'created_at', 'changes_summary']

class DocumentCommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = DocumentComment
        fields = ['id', 'content', 'author', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']