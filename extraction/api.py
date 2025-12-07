"""
Django Ninja API endpoints for the extraction pipeline.
"""
import os
# HARDCODE Prefect to ephemeral mode BEFORE importing Prefect flows
# Force empty string to disable Prefect server requirement
os.environ['PREFECT_API_URL'] = ''

from ninja_extra import api_controller, route
from ninja import Schema
from typing import List, Optional
from pathlib import Path
from extraction.flows.extraction_flow import document_extraction_flow
# Lazy import - will import when needed
# from extraction.services.vector_store import VectorStore
from extraction.models import ProjectTask, CostItem, RegulatoryRule, ExtractedImage
from loguru import logger


class ExtractionRequest(Schema):
    """Request schema for document extraction."""
    ura_circular_path: str
    project_schedule_path: Optional[str] = None
    construction_costing_path: Optional[str] = None
    output_dir: str = "extracted_data"


class ExtractionResponse(Schema):
    """Response schema for extraction."""
    success: bool
    message: str
    results: Optional[dict] = None


class SearchRequest(Schema):
    """Request schema for semantic search."""
    query: str
    n_results: int = 5
    document_type: Optional[str] = None


class SearchResult(Schema):
    """Schema for search result."""
    document: str
    metadata: dict
    distance: Optional[float] = None


class SearchResponse(Schema):
    """Response schema for search."""
    results: List[SearchResult]
    total: int


@api_controller("/extraction", tags=["Extraction"])
class ExtractionController:
    """API controller for document extraction."""
    
    @route.post("/extract", response=ExtractionResponse)
    def extract_documents(self, payload: ExtractionRequest):
        """Trigger document extraction pipeline."""
        try:
            # Validate paths
            ura_path = Path(payload.ura_circular_path)
            if not ura_path.exists():
                return ExtractionResponse(
                    success=False,
                    message=f"URA Circular file not found: {payload.ura_circular_path}"
                )
            
            project_schedule_path = None
            if payload.project_schedule_path:
                schedule_path = Path(payload.project_schedule_path)
                if not schedule_path.exists():
                    return ExtractionResponse(
                        success=False,
                        message=f"Project Schedule file not found: {payload.project_schedule_path}"
                    )
                project_schedule_path = str(schedule_path)
            
            construction_costing_path = None
            if payload.construction_costing_path:
                costing_path = Path(payload.construction_costing_path)
                if not costing_path.exists():
                    return ExtractionResponse(
                        success=False,
                        message=f"Construction Costing file not found: {payload.construction_costing_path}"
                    )
                construction_costing_path = str(costing_path)
            
            # Run extraction flow
            results = document_extraction_flow(
                ura_circular_path=str(ura_path),
                project_schedule_path=project_schedule_path,
                construction_costing_path=construction_costing_path,
                output_dir=payload.output_dir
            )
            
            if results.get('errors'):
                return ExtractionResponse(
                    success=False,
                    message=f"Extraction completed with errors: {', '.join(results['errors'])}",
                    results=results
                )
            
            return ExtractionResponse(
                success=True,
                message="Extraction completed successfully",
                results=results
            )
        except Exception as e:
            logger.error(f"Error in extraction endpoint: {e}")
            return ExtractionResponse(
                success=False,
                message=f"Extraction failed: {str(e)}"
            )
    
    @route.get("/tasks", response=List[dict])
    def get_tasks(self):
        """Get all project tasks."""
        tasks = ProjectTask.objects.all()
        return [
            {
                'task_id': task.task_id,
                'task_name': task.task_name,
                'duration_days': task.duration_days,
                'start_date': str(task.start_date),
                'finish_date': str(task.finish_date)
            }
            for task in tasks
        ]
    
    @route.get("/rules", response=List[dict])
    def get_rules(self):
        """Get all regulatory rules."""
        rules = RegulatoryRule.objects.all()
        return [
            {
                'rule_id': rule.rule_id,
                'rule_summary': rule.rule_summary,
                'measurement_basis': rule.measurement_basis
            }
            for rule in rules
        ]
    
    @route.get("/cost-items", response=List[dict])
    def get_cost_items(self):
        """Get all cost items."""
        items = CostItem.objects.all()
        return [
            {
                'item_name': item.item_name,
                'quantity': str(item.quantity),
                'unit_price_yen': str(item.unit_price_yen),
                'total_cost_yen': str(item.total_cost_yen),
                'cost_type': item.cost_type
            }
            for item in items
        ]
    
    @route.get("/images", response=List[dict])
    def get_images(self):
        """Get all extracted images."""
        images = ExtractedImage.objects.all()
        return [
            {
                'document_name': img.document_name,
                'image_path': img.image_path,
                'labels': img.labels,
                'page_number': img.page_number
            }
            for img in images
        ]
    
    @route.post("/search", response=SearchResponse)
    def semantic_search(self, payload: SearchRequest):
        """Perform semantic search on documents."""
        try:
            from extraction.services.vector_store import VectorStore
            vector_store = VectorStore()
            
            # Build filter if document_type specified
            filter_metadata = None
            if payload.document_type:
                filter_metadata = {'document_type': payload.document_type}
            
            results = vector_store.search(
                query=payload.query,
                n_results=payload.n_results,
                filter_metadata=filter_metadata
            )
            
            search_results = [
                SearchResult(
                    document=r['document'],
                    metadata=r['metadata'],
                    distance=r.get('distance')
                )
                for r in results
            ]
            
            return SearchResponse(
                results=search_results,
                total=len(search_results)
            )
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return SearchResponse(results=[], total=0)


# Controller is registered in urls.py using api.register_controllers()
