#!/usr/bin/env python
"""Quick script to check extraction results."""
import os
import sys
import django

sys.path.insert(0, '.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_contextualizer.settings')
django.setup()

from extraction.models import CostItem, ProjectTask

print("=== EXTRACTION RESULTS ===\n")
print(f"Cost Items Total: {CostItem.objects.count()}")
print(f"Cost Items with values > 0: {CostItem.objects.exclude(quantity=0, unit_price_yen=0, total_cost_yen=0).count()}")
print(f"Cost Items with all zeros: {CostItem.objects.filter(quantity=0, unit_price_yen=0, total_cost_yen=0).count()}")
print(f"\nProject Tasks: {ProjectTask.objects.count()}")

print("\n=== Sample Valid Cost Items ===")
for item in CostItem.objects.exclude(quantity=0, unit_price_yen=0, total_cost_yen=0)[:5]:
    print(f"  - {item.item_name[:60]}")
    print(f"    qty={item.quantity}, price={item.unit_price_yen}, total={item.total_cost_yen}")

print("\n=== Sample Tasks ===")
for task in ProjectTask.objects.all()[:10]:
    print(f"  - Task {task.task_id}: {task.task_name[:70]} (duration: {task.duration_days} days)")

print("\n=== Zero-Value Items (should be filtered out) ===")
zero_items = CostItem.objects.filter(quantity=0, unit_price_yen=0, total_cost_yen=0)[:10]
print(f"Found {CostItem.objects.filter(quantity=0, unit_price_yen=0, total_cost_yen=0).count()} zero-value items")
for item in zero_items:
    print(f"  - {item.item_name[:60]}")
