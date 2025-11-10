from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Department
from .serializers import DepartmentSerializer, DepartmentCreateSerializer
from accounts.models import User

class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return DepartmentCreateSerializer
        return DepartmentSerializer
    
    def perform_create(self, serializer):
        # Seul l'admin peut créer des départements
        if not self.request.user.is_admin:
            raise PermissionError("Seul l'administrateur peut créer des départements")
        serializer.save()

class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_update(self, serializer):
        if not self.request.user.is_admin:
            raise PermissionError("Seul l'administrateur peut modifier des départements")
        serializer.save()
    
    def perform_destroy(self, serializer):
        if not self.request.user.is_admin:
            raise PermissionError("Seul l'administrateur peut supprimer des départements")
        # Soft delete
        serializer.is_active = False
        serializer.save()

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def assign_user_to_department(request, user_id, department_id):
    if not request.user.is_admin:
        return Response({'error': 'Permission refusée'}, status=status.HTTP_403_FORBIDDEN)
    
    user = get_object_or_404(User, id=user_id)
    department = get_object_or_404(Department, id=department_id)
    
    user.department = department
    user.save()
    
    return Response({
        'message': f'{user.get_full_name()} assigné au département {department.name}'
    })