import os
import sys

# Add the project root to Python path so Django can find the settings module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Nimit_digi_library.settings')

from django.core.wsgi import get_wsgi_application

# Vercel expects the WSGI callable to be named 'app'
app = get_wsgi_application()
