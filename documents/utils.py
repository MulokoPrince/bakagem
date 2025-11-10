import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from django.conf import settings
from django.core.files.base import ContentFile
import io

def generate_pdf_report(document):
    """
    Génère un rapport PDF pour un document donné
    """
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    
    # Titre du document
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 750, f"Rapport: {document.title}")
    
    # Informations du document
    p.setFont("Helvetica", 12)
    y_position = 700
    
    info_fields = [
        f"Auteur: {document.author.get_full_name()}",
        f"Département: {document.department.name}",
        f"Type: {document.get_document_type_display()}",
        f"Statut: {document.get_status_display()}",
        f"Créé le: {document.created_at.strftime('%d/%m/%Y %H:%M')}",
    ]
    
    if document.sent_at:
        info_fields.append(f"Envoyé le: {document.sent_at.strftime('%d/%m/%Y %H:%M')}")
    
    if document.recipient:
        info_fields.append(f"Destinataire: {document.recipient.get_full_name()}")
    
    for field in info_fields:
        p.drawString(100, y_position, field)
        y_position -= 20
    
    # Description
    if document.description:
        y_position -= 20
        p.setFont("Helvetica-Bold", 12)
        p.drawString(100, y_position, "Description:")
        y_position -= 15
        p.setFont("Helvetica", 10)
        # Diviser la description en lignes
        words = document.description.split()
        line = ""
        for word in words:
            if len(line + word) < 80:
                line += word + " "
            else:
                p.drawString(100, y_position, line)
                y_position -= 15
                line = word + " "
        if line:
            p.drawString(100, y_position, line)
    
    p.showPage()
    p.save()
    
    # Sauvegarder le PDF
    buffer.seek(0)
    pdf_filename = f"rapport_{document.id}_{document.title.replace(' ', '_')}.pdf"
    pdf_path = os.path.join('documents', 'pdf', pdf_filename)
    
    # Créer le dossier s'il n'existe pas
    full_path = os.path.join(settings.MEDIA_ROOT, 'documents', 'pdf')
    os.makedirs(full_path, exist_ok=True)
    
    # Sauvegarder le fichier
    with open(os.path.join(settings.MEDIA_ROOT, pdf_path), 'wb') as f:
        f.write(buffer.getvalue())
    
    return f"{settings.MEDIA_URL}{pdf_path}"