"""
Prefect 3 flow for document extraction pipeline.
"""
import os
# HARDCODE Prefect to ephemeral mode BEFORE importing Prefect
# Force empty string to disable Prefect server requirement
os.environ['PREFECT_API_URL'] = ''

from prefect import flow, task, get_run_logger
from prefect.task_runners import ConcurrentTaskRunner
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger
import django

# Initialize Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_contextualizer.settings')
django.setup()

from django.conf import settings
from extraction.services.pdf_extractor import (
    URACircularExtractor, 
    ProjectScheduleExtractor,
    ConstructionCostingExtractor
)
# Lazy import to avoid issues during Django startup
# from extraction.services.vector_store import VectorStore
from extraction.services.dlt_pipeline import create_dlt_pipeline, load_structured_data
from extraction.models import ProjectTask, CostItem, RegulatoryRule, ExtractedImage


@task(name="extract_ura_circular", retries=2, retry_delay_seconds=5)
def extract_ura_circular_task(pdf_path: str, output_dir: str) -> Dict[str, Any]:
    """Extract data from URA Circular PDF."""
    log = get_run_logger()
    log.info(f"Extracting URA Circular from: {pdf_path}")
    
    try:
        extractor = URACircularExtractor(pdf_path)
        
        # Extract text
        text = extractor.extract_text()
        log.info(f"Extracted {len(text)} characters from URA Circular")
        
        # Extract regulatory rules
        rules = extractor.extract_regulatory_rules()
        log.info(f"Extracted {len(rules)} regulatory rules")
        
        # Extract images with labels
        output_path = Path(output_dir)
        images = extractor.extract_images(output_path)
        log.info(f"Extracted {len(images)} images")
        
        return {
            'text': text,
            'rules': rules,
            'images': images,
            'document_type': 'ura_circular',
            'document_name': Path(pdf_path).stem
        }
    except Exception as e:
        log.error(f"Error extracting URA Circular: {e}")
        raise


@task(name="extract_project_schedule", retries=2, retry_delay_seconds=5)
def extract_project_schedule_task(pdf_path: str) -> Dict[str, Any]:
    """Extract data from Project Schedule PDF."""
    log = get_run_logger()
    log.info(f"Extracting Project Schedule from: {pdf_path}")
    
    try:
        extractor = ProjectScheduleExtractor(pdf_path)
        
        # Extract text
        text = extractor.extract_text()
        log.info(f"Extracted {len(text)} characters from Project Schedule")
        
        # Extract tasks
        tasks = extractor.extract_tasks()
        log.info(f"Extracted {len(tasks)} tasks")
        
        return {
            'text': text,
            'tasks': tasks,
            'document_type': 'project_schedule',
            'document_name': Path(pdf_path).stem
        }
    except Exception as e:
        log.error(f"Error extracting Project Schedule: {e}")
        raise


@task(name="extract_construction_costing", retries=2, retry_delay_seconds=5)
def extract_construction_costing_task(pdf_path: str) -> Dict[str, Any]:
    """Extract data from Construction Planning and Costing PDF."""
    log = get_run_logger()
    log.info(f"Extracting Construction Planning and Costing from: {pdf_path}")
    
    try:
        extractor = ConstructionCostingExtractor(pdf_path)
        
        # Extract text
        text = extractor.extract_text()
        log.info(f"Extracted {len(text)} characters from Construction Planning and Costing")
        
        # Extract cost items
        cost_items = extractor.extract_cost_items()
        log.info(f"Extracted {len(cost_items)} cost items")
        
        return {
            'text': text,
            'cost_items': cost_items,
            'document_type': 'construction_costing',
            'document_name': Path(pdf_path).stem
        }
    except Exception as e:
        log.error(f"Error extracting Construction Planning and Costing: {e}")
        raise


@task(name="load_to_postgresql_with_dlt")
def load_to_postgresql_with_dlt_task(
    project_tasks: List[Dict[str, Any]] = None,
    cost_items: List[Dict[str, Any]] = None,
    regulatory_rules: List[Dict[str, Any]] = None
):
    """Load structured data to PostgreSQL using dltHub."""
    log = get_run_logger()
    
    try:
        # Get database configuration from Django settings
        db_config = settings.DATABASES['default']
        
        # Create dlt pipeline with individual parameters for better error handling
        pipeline = create_dlt_pipeline(
            destination_type="postgres",
            db_name=db_config['NAME'],
            db_user=db_config['USER'],
            db_password=db_config['PASSWORD'],
            db_host=db_config['HOST'],
            db_port=str(db_config['PORT'])
        )
        
        # Load data using dlt
        load_info = load_structured_data(
            pipeline=pipeline,
            project_tasks=project_tasks,
            cost_items=cost_items,
            regulatory_rules=regulatory_rules
        )
        
        log.info(f"Successfully loaded data to PostgreSQL using dlt: {load_info}")
        
        # Also load to Django ORM for API access (fallback/sync)
        if project_tasks:
            log.info(f"Syncing {len(project_tasks)} project tasks to Django ORM")
            for task_data in project_tasks:
                ProjectTask.objects.update_or_create(
                    task_id=task_data['task_id'],
                    defaults={
                        'task_name': task_data['task_name'],
                        'duration_days': task_data.get('duration_days', 0),
                        'start_date': task_data.get('start_date'),
                        'finish_date': task_data.get('finish_date')
                    }
                )
        
        if cost_items:
            log.info(f"Syncing {len(cost_items)} cost items to Django ORM")
            for item_data in cost_items:
                CostItem.objects.update_or_create(
                    item_name=item_data['item_name'],
                    defaults={
                        'quantity': item_data.get('quantity', 0),
                        'unit_price_yen': item_data.get('unit_price_yen', 0),
                        'total_cost_yen': item_data.get('total_cost_yen', 0),
                        'cost_type': item_data.get('cost_type', 'local cost')
                    }
                )
        
        if regulatory_rules:
            log.info(f"Syncing {len(regulatory_rules)} regulatory rules to Django ORM")
            for rule_data in regulatory_rules:
                RegulatoryRule.objects.update_or_create(
                    rule_id=rule_data['rule_id'],
                    defaults={
                        'rule_summary': rule_data['rule_summary'],
                        'measurement_basis': rule_data['measurement_basis']
                    }
                )
        
        return True
    except Exception as e:
        log.error(f"Error loading to PostgreSQL with dlt: {e}")
        # Fallback to Django ORM if dlt fails
        log.warning("Falling back to Django ORM for data loading")
        try:
            if project_tasks:
                for task_data in project_tasks:
                    ProjectTask.objects.update_or_create(
                        task_id=task_data['task_id'],
                        defaults={
                            'task_name': task_data['task_name'],
                            'duration_days': task_data.get('duration_days', 0),
                            'start_date': task_data.get('start_date'),
                            'finish_date': task_data.get('finish_date')
                        }
                    )
            if cost_items:
                for item_data in cost_items:
                    CostItem.objects.update_or_create(
                        item_name=item_data['item_name'],
                        defaults={
                            'quantity': item_data.get('quantity', 0),
                            'unit_price_yen': item_data.get('unit_price_yen', 0),
                            'total_cost_yen': item_data.get('total_cost_yen', 0),
                            'cost_type': item_data.get('cost_type', 'local cost')
                        }
                    )
            if regulatory_rules:
                for rule_data in regulatory_rules:
                    RegulatoryRule.objects.update_or_create(
                        rule_id=rule_data['rule_id'],
                        defaults={
                            'rule_summary': rule_data['rule_summary'],
                            'measurement_basis': rule_data['measurement_basis']
                        }
                    )
            log.info("Successfully loaded data using Django ORM fallback")
            return True
        except Exception as e2:
            log.error(f"Error in Django ORM fallback: {e2}")
            raise


@task(name="load_images_to_postgresql")
def load_images_to_postgresql_task(images: List[Dict[str, Any]], document_name: str):
    """Load extracted images metadata to PostgreSQL."""
    log = get_run_logger()
    
    try:
        log.info(f"Loading {len(images)} images to PostgreSQL")
        for image_data in images:
            ExtractedImage.objects.update_or_create(
                document_name=document_name,
                page_number=image_data['page_number'],
                image_path=image_data['path'],
                defaults={
                    'labels': image_data.get('labels', [])
                }
            )
        log.info("Successfully loaded images to PostgreSQL")
        return True
    except Exception as e:
        log.error(f"Error loading images to PostgreSQL: {e}")
        raise


@task(name="load_to_vectordb")
def load_to_vectordb_task(documents: List[Dict[str, Any]]):
    """Load documents to ChromaDB for semantic search."""
    log = get_run_logger()
    
    try:
        from extraction.services.vector_store import VectorStore
        vector_store = VectorStore()
        
        for doc in documents:
            document_name = doc.get('document_name', 'unknown')
            text = doc.get('text', '')
            
            if text:
                vector_store.add_documents(
                    documents=[{
                        'text': text,
                        'document_type': doc.get('document_type', 'unknown'),
                        'source': doc.get('source', '')
                    }],
                    document_name=document_name
                )
        
        log.info("Successfully loaded documents to vector database")
        return True
    except Exception as e:
        log.error(f"Error loading to vector database: {e}")
        raise


@task(name="notify_on_failure")
def notify_on_failure_task(error_message: str, document_name: str):
    """Notify on extraction failure."""
    log = get_run_logger()
    log.error(f"EXTRACTION FAILED for {document_name}: {error_message}")
    # In production, this could send emails, Slack notifications, etc.
    return False


@flow(
    name="document_extraction_pipeline",
    task_runner=ConcurrentTaskRunner(),
    log_prints=True
)
def document_extraction_flow(
    ura_circular_path: str,
    project_schedule_path: Optional[str] = None,
    construction_costing_path: Optional[str] = None,
    output_dir: str = "extracted_data"
):
    """
    Main Prefect flow for document extraction pipeline.
    
    Args:
        ura_circular_path: Path to URA Circular PDF (mandatory)
        project_schedule_path: Path to Project Schedule PDF (optional)
        construction_costing_path: Path to Construction Planning and Costing PDF (optional)
        output_dir: Directory for extracted images and outputs
    """
    log = get_run_logger()
    log.info("Starting document extraction pipeline")
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    results = {
        'ura_circular': None,
        'project_schedule': None,
        'construction_costing': None,
        'errors': []
    }
    
    # Collect all structured data for batch loading
    all_project_tasks = []
    all_cost_items = []
    all_regulatory_rules = []
    
    # Extract URA Circular (mandatory)
    try:
        ura_result = extract_ura_circular_task(ura_circular_path, output_dir)
        results['ura_circular'] = ura_result
        
        # Collect regulatory rules
        if ura_result.get('rules'):
            all_regulatory_rules.extend(ura_result['rules'])
        
        # Load images to PostgreSQL (using Django ORM as images are not in dlt schema)
        if ura_result.get('images'):
            load_images_to_postgresql_task(
                images=ura_result['images'],
                document_name=ura_result['document_name']
            )
        
        # Load to vector DB
        load_to_vectordb_task([ura_result])
        
    except Exception as e:
        error_msg = str(e)
        results['errors'].append(f"URA Circular extraction failed: {error_msg}")
        notify_on_failure_task(error_msg, "URA Circular")
        logger.error(f"URA Circular extraction error: {error_msg}")
    
    # Extract Project Schedule (optional)
    if project_schedule_path:
        try:
            schedule_result = extract_project_schedule_task(project_schedule_path)
            results['project_schedule'] = schedule_result
            
            # Collect project tasks
            if schedule_result.get('tasks'):
                all_project_tasks.extend(schedule_result['tasks'])
            
            # Load to vector DB
            load_to_vectordb_task([schedule_result])
            
        except Exception as e:
            error_msg = str(e)
            results['errors'].append(f"Project Schedule extraction failed: {error_msg}")
            notify_on_failure_task(error_msg, "Project Schedule")
            logger.error(f"Project Schedule extraction error: {error_msg}")
    
    # Extract Construction Planning and Costing (optional)
    if construction_costing_path:
        try:
            costing_result = extract_construction_costing_task(construction_costing_path)
            results['construction_costing'] = costing_result
            
            # Collect cost items
            if costing_result.get('cost_items'):
                all_cost_items.extend(costing_result['cost_items'])
            
            # Load to vector DB
            load_to_vectordb_task([costing_result])
            
        except Exception as e:
            error_msg = str(e)
            results['errors'].append(f"Construction Costing extraction failed: {error_msg}")
            notify_on_failure_task(error_msg, "Construction Costing")
            logger.error(f"Construction Costing extraction error: {error_msg}")
    
    # Batch load all structured data using dltHub
    if all_project_tasks or all_cost_items or all_regulatory_rules:
        try:
            load_to_postgresql_with_dlt_task(
                project_tasks=all_project_tasks if all_project_tasks else None,
                cost_items=all_cost_items if all_cost_items else None,
                regulatory_rules=all_regulatory_rules if all_regulatory_rules else None
            )
        except Exception as e:
            error_msg = str(e)
            results['errors'].append(f"Data loading failed: {error_msg}")
            notify_on_failure_task(error_msg, "Data Loading")
            logger.error(f"Data loading error: {error_msg}")
    
    log.info("Document extraction pipeline completed")
    return results


if __name__ == "__main__":
    # Example usage
    ura_path = "Sample files for extraction/URA-Circular on GFA area definition.pdf"
    schedule_path = "Sample files for extraction/Project schedule document.pdf"
    
    result = document_extraction_flow(
        ura_circular_path=ura_path,
        project_schedule_path=schedule_path,
        output_dir="extracted_data"
    )
    print(result)
