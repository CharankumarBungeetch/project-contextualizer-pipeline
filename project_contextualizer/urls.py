"""
URL configuration for project_contextualizer project.
"""
from django.contrib import admin
from django.urls import path
from ninja_extra import NinjaExtraAPI

from extraction.api import ExtractionController

api = NinjaExtraAPI(
    title="Project Contextualizer API",
    version="1.0.0",
    description="API for document extraction and contextualization pipeline"
)

api.register_controllers(ExtractionController)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', api.urls),
]
