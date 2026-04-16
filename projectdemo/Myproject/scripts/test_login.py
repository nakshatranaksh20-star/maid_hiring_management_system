import os
import sys
from pathlib import Path

# Ensure project package is on sys.path so Django settings module can be imported
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Myproject.settings')
import django
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from myapp.models import Profile

user, created = User.objects.get_or_create(username='testuser')
if created:
    user.set_password('testpass')
    user.save()

Profile.objects.get_or_create(user=user, defaults={'role': 'user'})

u = authenticate(username='testuser', password='testpass')
print('auth ok', u is not None, u.username if u else None)
