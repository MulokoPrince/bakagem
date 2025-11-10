from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from accounts.models import User
from departments.models import Department
from documents.models import Document
from messaging.models import Conversation, Message
import json

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            user.is_online = True
            user.save()
            return redirect('dashboard')
        else:
            messages.error(request, 'Identifiants invalides')
    
    return render(request, 'dashboard/login.html')

def logout_view(request):
    if request.user.is_authenticated:
        request.user.is_online = False
        request.user.save()
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    user = request.user
    context = {
        'user': user,
        'is_admin': user.is_admin,
    }
    
    if user.is_admin:
        # Données pour l'admin
        context.update({
            'total_users': User.objects.count(),
            'total_departments': Department.objects.filter(is_active=True).count(),
            'total_documents': Document.objects.count(),
            'recent_documents': Document.objects.order_by('-created_at')[:5],
            'departments': Department.objects.filter(is_active=True),
        })
    else:
        # Données pour l'utilisateur normal
        context.update({
            'my_documents': Document.objects.filter(author=user).order_by('-created_at')[:5],
            'department_documents': Document.objects.filter(department=user.department).order_by('-created_at')[:5] if user.department else [],
            'unread_messages': Message.objects.filter(
                conversation__participants=user,
                is_read=False
            ).exclude(sender=user).count(),
        })
    
    return render(request, 'dashboard/dashboard.html', context)

@login_required
def documents_view(request):
    user = request.user
    
    if user.is_admin:
        documents = Document.objects.all().order_by('-created_at')
    else:
        documents = Document.objects.filter(
            models.Q(author=user) | models.Q(department=user.department)
        ).distinct().order_by('-created_at')
    
    return render(request, 'dashboard/documents.html', {
        'documents': documents,
        'user': user
    })

@login_required
def messaging_view(request):
    user = request.user
    
    if user.is_admin:
        conversations = Conversation.objects.filter(is_active=True).order_by('-updated_at')
    else:
        conversations = Conversation.objects.filter(
            participants=user,
            is_active=True
        ).distinct().order_by('-updated_at')
    
    return render(request, 'dashboard/messaging.html', {
        'conversations': conversations,
        'user': user
    })

@login_required
def admin_users_view(request):
    if not request.user.is_admin:
        return redirect('dashboard')
    
    users = User.objects.all().order_by('username')
    departments = Department.objects.filter(is_active=True)
    
    return render(request, 'dashboard/admin/users.html', {
        'users': users,
        'departments': departments
    })

@login_required
def admin_departments_view(request):
    if not request.user.is_admin:
        return redirect('dashboard')
    
    departments = Department.objects.all().order_by('name')
    
    return render(request, 'dashboard/admin/departments.html', {
        'departments': departments
    })

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def create_document_ajax(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            document = Document.objects.create(
                title=data.get('title'),
                description=data.get('description'),
                document_type=data.get('document_type', 'excel'),
                author=request.user,
                department=request.user.department
            )
            return JsonResponse({
                'success': True,
                'document_id': document.id,
                'message': 'Document créé avec succès'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'success': False, 'error': 'Méthode non autorisée'}, status=405)