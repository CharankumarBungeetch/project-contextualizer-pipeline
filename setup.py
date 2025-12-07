"""
Setup script for the project.
"""
from setuptools import setup, find_packages

setup(
    name="project-contextualizer",
    version="1.0.0",
    description="Document extraction and contextualization pipeline",
    packages=find_packages(),
    install_requires=[
        "Django>=4.2.7",
        "django-ninja>=1.0.1",
        "django-ninja-extra>=0.20.0",
        "prefect>=3.0.0",
        "pdfplumber>=0.10.3",
        "chromadb>=0.4.18",
        "sentence-transformers>=2.2.2",
        "dlt>=0.3.16",
        "loguru>=0.7.2",
    ],
)
