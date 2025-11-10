from django.urls import path
from . import views

urlpatterns = [
    path('', views.DocumentListCreateView.as_view(), name='document-list-create'),
    path('<int:pk>/', views.DocumentDetailView.as_view(), name='document-detail'),
    path('<int:document_id>/send/', views.send_document, name='send-document'),
    path('<int:document_id>/pdf/', views.generate_pdf, name='generate-pdf'),
    path('<int:document_id>/comments/', views.DocumentCommentListCreateView.as_view(), name='document-comments'),
]