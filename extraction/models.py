"""
Django models for structured data storage (Schema 1: PostgreSQL)
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class ProjectTask(models.Model):
    """Model for project schedule tasks extracted from Project Schedule Document."""
    task_id = models.IntegerField(unique=True, db_index=True)
    task_name = models.CharField(max_length=500)
    duration_days = models.IntegerField(validators=[MinValueValidator(0)])
    start_date = models.DateField(null=True, blank=True)
    finish_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'project_tasks'
        ordering = ['task_id']

    def __str__(self):
        return f"Task {self.task_id}: {self.task_name}"


class CostItem(models.Model):
    """Model for cost items extracted from Construction Planning and Costing document."""
    item_name = models.CharField(max_length=500)
    quantity = models.DecimalField(max_digits=20, decimal_places=4)
    unit_price_yen = models.DecimalField(max_digits=20, decimal_places=2)
    total_cost_yen = models.DecimalField(max_digits=20, decimal_places=2)
    cost_type = models.CharField(max_length=50)  # "Foreign cost" or "local cost"
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cost_items'
        ordering = ['-total_cost_yen']

    def __str__(self):
        return f"{self.item_name} - {self.cost_type}"


class RegulatoryRule(models.Model):
    """Model for regulatory rules extracted from URA Circular on GFA Area Definition."""
    rule_id = models.CharField(max_length=50, unique=True, db_index=True)
    rule_summary = models.TextField()
    measurement_basis = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'regulatory_rules'
        ordering = ['rule_id']

    def __str__(self):
        return f"{self.rule_id}: {self.rule_summary[:50]}..."


class ExtractedImage(models.Model):
    """Model for images extracted from documents (especially URA Circular)."""
    document_name = models.CharField(max_length=255)
    image_path = models.CharField(max_length=500)
    labels = models.JSONField(default=list, help_text="List of labels/tags for the image")
    page_number = models.IntegerField()
    extracted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'extracted_images'
        ordering = ['document_name', 'page_number']

    def __str__(self):
        return f"{self.document_name} - Page {self.page_number}"
