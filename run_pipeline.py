#!/usr/bin/env python
"""
Script to run the extraction pipeline.
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_contextualizer.settings')

# Disable Prefect API server requirement (use ephemeral API)
os.environ.setdefault('PREFECT_API_URL', '')

import django
django.setup()

# Suppress PostHog telemetry errors
import logging
logging.getLogger('posthog').setLevel(logging.CRITICAL)
logging.getLogger('prefect._internal.concurrency').setLevel(logging.CRITICAL)

from extraction.flows.extraction_flow import document_extraction_flow
from loguru import logger


def main():
    """Run the extraction pipeline."""
    # Paths to sample documents
    base_path = Path(__file__).parent
    ura_path = base_path / "Sample files for extraction" / "URA-Circular on GFA area definition.pdf"
    schedule_path = base_path / "Sample files for extraction" / "Project schedule document.pdf"
    costing_path = base_path / "Sample files for extraction" / "Construction planning and costing.pdf"
    
    # Check if files exist
    if not ura_path.exists():
        logger.error(f"URA Circular file not found: {ura_path}")
        sys.exit(1)
    
    if not schedule_path.exists():
        logger.warning(f"Project Schedule file not found: {schedule_path}")
        schedule_path = None
    
    if not costing_path.exists():
        logger.warning(f"Construction Costing file not found: {costing_path}")
        costing_path = None
    
    # Output directory
    output_dir = base_path / "extracted_data"
    output_dir.mkdir(exist_ok=True)
    
    logger.info("Starting extraction pipeline...")
    logger.info(f"URA Circular: {ura_path}")
    if schedule_path:
        logger.info(f"Project Schedule: {schedule_path}")
    if costing_path:
        logger.info(f"Construction Costing: {costing_path}")
    
    # Run the flow
    try:
        results = document_extraction_flow(
            ura_circular_path=str(ura_path),
            project_schedule_path=str(schedule_path) if schedule_path else None,
            construction_costing_path=str(costing_path) if costing_path else None,
            output_dir=str(output_dir)
        )
        
        logger.info("Pipeline completed successfully!")
        logger.info(f"Results: {results}")
        
        if results.get('errors'):
            logger.warning(f"Errors occurred: {results['errors']}")
        
        return 0
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
