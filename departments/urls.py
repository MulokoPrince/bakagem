from django.urls import path
from . import views

urlpatterns = [
    path('', views.DepartmentListCreateView.as_view(), name='department-list-create'),
    path('<int:pk>/', views.DepartmentDetailView.as_view(), name='department-detail'),
    path('assign/<int:user_id>/<int:department_id>/', views.assign_user_to_department, name='assign-user'),
]