from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('documents/', views.documents_view, name='documents'),
    path('messaging/', views.messaging_view, name='messaging'),
    path('admin/users/', views.admin_users_view, name='admin-users'),
    path('admin/departments/', views.admin_departments_view, name='admin-departments'),
    path('api/create-document/', views.create_document_ajax, name='create-document-ajax'),
]