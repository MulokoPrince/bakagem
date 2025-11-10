#!/usr/bin/env python
import os
import django
from django.contrib.auth import get_user_model

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'collaborative_app.settings')
django.setup()

User = get_user_model()

# Créer un superutilisateur admin
if not User.objects.filter(username='admin').exists():
    admin_user = User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='admin123',
        first_name='Administrateur',
        last_name='Système',
        role='admin'
    )
    print('Superutilisateur admin créé avec succès!')
    print('Username: admin')
    print('Password: admin123')

# Créer quelques utilisateurs de test
if not User.objects.filter(username='comptable1').exists():
    comptable = User.objects.create_user(
        username='comptable1',
        email='comptable1@example.com',
        password='comptable123',
        first_name='Jean',
        last_name='Dupont',
        role='user'
    )
    print('Utilisateur comptable1 créé!')

if not User.objects.filter(username='chef_dept').exists():
    chef = User.objects.create_user(
        username='chef_dept',
        email='chef@example.com',
        password='chef123',
        first_name='Marie',
        last_name='Martin',
        role='user'
    )
    print('Utilisateur chef_dept créé!')

print('Configuration initiale terminée!')