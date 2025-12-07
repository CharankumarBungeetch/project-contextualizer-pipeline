from django.contrib import admin
from .models import ProjectTask, CostItem, RegulatoryRule, ExtractedImage


@admin.register(ProjectTask)
class ProjectTaskAdmin(admin.ModelAdmin):
    list_display = ['task_id', 'task_name', 'duration_days', 'start_date', 'finish_date']
    list_filter = ['start_date', 'finish_date']
    search_fields = ['task_name']


@admin.register(CostItem)
class CostItemAdmin(admin.ModelAdmin):
    list_display = ['item_name', 'quantity', 'unit_price_yen', 'total_cost_yen', 'cost_type']
    list_filter = ['cost_type']
    search_fields = ['item_name']


@admin.register(RegulatoryRule)
class RegulatoryRuleAdmin(admin.ModelAdmin):
    list_display = ['rule_id', 'rule_summary', 'measurement_basis']
    search_fields = ['rule_id', 'rule_summary']


@admin.register(ExtractedImage)
class ExtractedImageAdmin(admin.ModelAdmin):
    list_display = ['document_name', 'page_number', 'extracted_at']
    list_filter = ['document_name', 'extracted_at']
    search_fields = ['document_name', 'labels']
