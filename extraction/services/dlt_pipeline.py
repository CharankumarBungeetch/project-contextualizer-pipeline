"""
dltHub pipeline for data transformation and loading.
"""
import dlt
from typing import List, Dict, Any, Iterator
from loguru import logger


@dlt.resource(name="project_tasks", write_disposition="merge", primary_key="task_id")
def project_tasks_resource(tasks: List[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
    """dlt resource for project tasks."""
    for task in tasks:
        yield {
            'task_id': task.get('task_id'),
            'task_name': task.get('task_name'),
            'duration_days': task.get('duration_days', 0),
            'start_date': task.get('start_date'),
            'finish_date': task.get('finish_date')
        }


@dlt.resource(name="cost_items", write_disposition="merge", primary_key="item_name")
def cost_items_resource(items: List[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
    """dlt resource for cost items."""
    for item in items:
        yield {
            'item_name': item.get('item_name'),
            'quantity': item.get('quantity', 0),
            'unit_price_yen': item.get('unit_price_yen', 0),
            'total_cost_yen': item.get('total_cost_yen', 0),
            'cost_type': item.get('cost_type', 'unknown')
        }


@dlt.resource(name="regulatory_rules", write_disposition="merge", primary_key="rule_id")
def regulatory_rules_resource(rules: List[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
    """dlt resource for regulatory rules."""
    for rule in rules:
        yield {
            'rule_id': rule.get('rule_id'),
            'rule_summary': rule.get('rule_summary'),
            'measurement_basis': rule.get('measurement_basis')
        }


def create_dlt_pipeline(
    destination_type: str = "postgres", 
    connection_string: str = None,
    db_name: str = None,
    db_user: str = None,
    db_password: str = None,
    db_host: str = None,
    db_port: str = None
):
    """Create a dlt pipeline for loading data to PostgreSQL."""
    if destination_type == "postgres":
        # Build connection string if individual parameters provided
        if not connection_string:
            if db_name and db_user and db_password and db_host:
                db_port = db_port or "5432"
                connection_string = (
                    f"postgresql://{db_user}:{db_password}"
                    f"@{db_host}:{db_port}/{db_name}"
                )
            else:
                raise ValueError("PostgreSQL connection string or individual parameters required")
        
        try:
            # Try using connection string directly
            pipeline = dlt.pipeline(
                pipeline_name="project_contextualizer",
                destination=dlt.destinations.postgres(credentials=connection_string),
                dataset_name="extracted_data"
            )
            return pipeline
        except Exception as e:
            logger.warning(f"Error creating dlt pipeline with connection string: {e}")
            # Fallback: try with individual parameters
            if db_name and db_user and db_password and db_host:
                try:
                    pipeline = dlt.pipeline(
                        pipeline_name="project_contextualizer",
                        destination=dlt.destinations.postgres(
                            credentials={
                                'database': db_name,
                                'username': db_user,
                                'password': db_password,
                                'host': db_host,
                                'port': int(db_port) if db_port else 5432
                            }
                        ),
                        dataset_name="extracted_data"
                    )
                    return pipeline
                except Exception as e2:
                    logger.error(f"Error creating dlt pipeline with individual params: {e2}")
                    raise
            else:
                raise
    else:
        raise ValueError(f"Unsupported destination type: {destination_type}")


def load_structured_data(
    pipeline,
    project_tasks: List[Dict[str, Any]] = None,
    cost_items: List[Dict[str, Any]] = None,
    regulatory_rules: List[Dict[str, Any]] = None
):
    """Load structured data using dlt pipeline."""
    resources = []
    
    if project_tasks:
        resources.append(project_tasks_resource(tasks=project_tasks))
    
    if cost_items:
        resources.append(cost_items_resource(items=cost_items))
    
    if regulatory_rules:
        resources.append(regulatory_rules_resource(rules=regulatory_rules))
    
    if resources:
        info = pipeline.run(resources)
        logger.info(f"Loaded data using dlt: {info}")
        return info
    else:
        logger.warning("No data to load")
        return None
