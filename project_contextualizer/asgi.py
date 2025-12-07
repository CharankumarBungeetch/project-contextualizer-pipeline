"""
ASGI config for project_contextualizer project.
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_contextualizer.settings')

application = get_asgi_application()
