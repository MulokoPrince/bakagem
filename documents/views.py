from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from .models import Document, DocumentVersion, DocumentComment
from .serializers import DocumentSerializer, DocumentCreateSerializer, DocumentVersionSerializer, DocumentCommentSerializer
from .utils import generate_pdf_report

class DocumentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Document.objects.all()
        else:
            # Les utilisateurs ne voient que leurs documents et ceux de leur département
            return Document.objects.filter(
                models.Q(author=user) | models.Q(department=user.department)
            ).distinct()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return DocumentCreateSerializer
        return DocumentSerializer
    
    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user,
            department=self.request.user.department
        )

class DocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Document.objects.all()
        else:
            return Document.objects.filter(
                models.Q(author=user) | models.Q(department=user.department)
            ).distinct()

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def send_document(request, document_id):
    document = get_object_or_404(Document, id=document_id)
    
    # Vérifier que l'utilisateur peut envoyer ce document
    if document.author != request.user and not request.user.is_admin:
        return Response({'error': 'Permission refusée'}, status=status.HTTP_403_FORBIDDEN)
    
    recipient_id = request.data.get('recipient_id')
    if recipient_id:
        recipient = get_object_or_404(User, id=recipient_id)
        document.recipient = recipient
    
    document.status = 'sent'
    document.sent_at = timezone.now()
    document.save()
    
    # Envoyer notification email
    if document.recipient:
        send_mail(
            subject=f'Nouveau document: {document.title}',
            message=f'Vous avez reçu un nouveau document de {document.author.get_full_name()}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[document.recipient.email],
            fail_silently=True,
        )
    
    return Response({
        'message': 'Document envoyé avec succès',
        'document': DocumentSerializer(document).data
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_pdf(request, document_id):
    document = get_object_or_404(Document, id=document_id)
    
    # Vérifier les permissions
    user = request.user
    if not user.is_admin and document.author != user and document.department != user.department:
        return Response({'error': 'Permission refusée'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        pdf_file = generate_pdf_report(document)
        return Response({
            'pdf_url': pdf_file,
            'message': 'PDF généré avec succès'
        })
    except Exception as e:
        return Response({
            'error': f'Erreur lors de la génération du PDF: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DocumentCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = DocumentCommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        document_id = self.kwargs['document_id']
        return DocumentComment.objects.filter(document_id=document_id)
    
    def perform_create(self, serializer):
        document_id = self.kwargs['document_id']
        document = get_object_or_404(Document, id=document_id)
        serializer.save(author=self.request.user, document=document)