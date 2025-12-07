# SQL Query Results - Data Ingestion Evidence

This document contains SQL query results showing successful data ingestion into PostgreSQL.

## Database Connection

```bash
# Connect to database
psql -U postgres -h localhost -p 5433 -d project_contextualizer
```

## Data Counts

### Total Records Extracted

```sql
-- Count all extracted data
SELECT 
    'Project Tasks' as table_name, 
    COUNT(*) as count 
FROM project_tasks
UNION ALL
SELECT 
    'Cost Items', 
    COUNT(*) 
FROM cost_items
UNION ALL
SELECT 
    'Regulatory Rules', 
    COUNT(*) 
FROM regulatory_rules
UNION ALL
SELECT 
    'Extracted Images', 
    COUNT(*) 
FROM extracted_images;
```

**Results:**
| Table Name | Count |
|------------|-------|
| Project Tasks | [Fill in] |
| Cost Items | [Fill in] |
| Regulatory Rules | [Fill in] |
| Extracted Images | [Fill in] |

## Project Tasks

### Sample Project Tasks

```sql
SELECT 
    task_id,
    task_name,
    duration_days,
    start_date,
    finish_date
FROM project_tasks
ORDER BY task_id
LIMIT 10;
```

**Results:**
[Paste query results here]

### Task Statistics

```sql
SELECT 
    COUNT(*) as total_tasks,
    AVG(duration_days) as avg_duration_days,
    MIN(start_date) as earliest_start,
    MAX(finish_date) as latest_finish
FROM project_tasks;
```

**Results:**
[Paste query results here]

## Cost Items

### Sample Cost Items

```sql
SELECT 
    item_name,
    quantity,
    unit_price_yen,
    total_cost_yen,
    cost_type
FROM cost_items
ORDER BY total_cost_yen DESC
LIMIT 10;
```

**Results:**
[Paste query results here]

### Cost Statistics

```sql
SELECT 
    cost_type,
    COUNT(*) as item_count,
    SUM(total_cost_yen) as total_cost_yen,
    AVG(unit_price_yen) as avg_unit_price
FROM cost_items
GROUP BY cost_type;
```

**Results:**
[Paste query results here]

## Regulatory Rules

### Sample Regulatory Rules

```sql
SELECT 
    rule_id,
    rule_summary,
    measurement_basis
FROM regulatory_rules
ORDER BY rule_id
LIMIT 10;
```

**Results:**
[Paste query results here]

## Extracted Images

### Sample Extracted Images

```sql
SELECT 
    id,
    document_name,
    page_number,
    image_path,
    labels
FROM extracted_images
ORDER BY document_name, page_number
LIMIT 10;
```

**Results:**
[Paste query results here]

### Image Statistics

```sql
SELECT 
    document_name,
    COUNT(*) as image_count,
    array_agg(DISTINCT page_number) as pages_with_images
FROM extracted_images
GROUP BY document_name;
```

**Results:**
[Paste query results here]

## Data Quality Checks

### Check for Null Values

```sql
-- Check for null task names
SELECT COUNT(*) as null_task_names
FROM project_tasks
WHERE task_name IS NULL;

-- Check for null cost item names
SELECT COUNT(*) as null_item_names
FROM cost_items
WHERE item_name IS NULL;

-- Check for null rule summaries
SELECT COUNT(*) as null_rule_summaries
FROM regulatory_rules
WHERE rule_summary IS NULL;
```

**Results:**
[Paste query results here]

### Check for Duplicates

```sql
-- Check for duplicate task IDs
SELECT task_id, COUNT(*) as count
FROM project_tasks
GROUP BY task_id
HAVING COUNT(*) > 1;

-- Check for duplicate cost item names
SELECT item_name, COUNT(*) as count
FROM cost_items
GROUP BY item_name
HAVING COUNT(*) > 1;
```

**Results:**
[Paste query results here]

## Verification Queries

### Verify Data Integrity

```sql
-- Verify all tasks have valid dates
SELECT COUNT(*) as invalid_dates
FROM project_tasks
WHERE start_date > finish_date;

-- Verify cost calculations
SELECT 
    item_name,
    quantity,
    unit_price_yen,
    total_cost_yen,
    (quantity * unit_price_yen) as calculated_total,
    ABS(total_cost_yen - (quantity * unit_price_yen)) as difference
FROM cost_items
WHERE ABS(total_cost_yen - (quantity * unit_price_yen)) > 0.01
LIMIT 10;
```

**Results:**
[Paste query results here]

## Screenshots

[Optional: Add screenshots of query results from your database client]

## Notes

- All data was extracted from the sample PDF documents:
  - `URA-Circular on GFA area definition.pdf`
  - `Project schedule document.pdf`
  - `Construction planning and costing.pdf`
- Data extraction was performed using the Prefect flow: `document_extraction_flow`
- Data was loaded into PostgreSQL using dltHub pipeline
- All timestamps and dates are in the format stored by the extraction pipeline
