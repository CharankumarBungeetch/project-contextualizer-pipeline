"""
Pytest configuration and fixtures.
"""
import pytest
import os
import django
from django.conf import settings

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_contextualizer.settings')
django.setup()


@pytest.fixture(scope='session')
def django_db_setup():
    """Set up test database."""
    settings.DATABASES['default'] = {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
        'ATOMIC_REQUESTS': False,
    }


@pytest.fixture
def sample_ura_circular_path():
    """Path to sample URA Circular PDF."""
    return "Sample files for extraction/URA-Circular on GFA area definition.pdf"


@pytest.fixture
def sample_project_schedule_path():
    """Path to sample Project Schedule PDF."""
    return "Sample files for extraction/Project schedule document.pdf"
