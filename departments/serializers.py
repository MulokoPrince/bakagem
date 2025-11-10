from rest_framework import serializers
from .models import Department
from accounts.serializers import UserSerializer

class DepartmentSerializer(serializers.ModelSerializer):
    user_count = serializers.ReadOnlyField()
    users = UserSerializer(many=True, read_only=True)
    
    class Meta:
        model = Department
        fields = ['id', 'name', 'description', 'head', 'user_count', 'users', 'created_at', 'is_active']
        read_only_fields = ['id', 'created_at', 'user_count']

class DepartmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['name', 'description', 'head', 'is_active']