# DAGs

The `json_normalization_pipeline` DAG orchestrates the full flow:

1. **load_config** - Load YAML configuration
2. **extract_json_files** - Read JSON files from `data/raw/{source_name}/`
3. **inspect_schema** - Profile input schema and save report
4. **flatten_root_records** - Flatten nested objects
5. **explode_nested_arrays** - Explode arrays into child tables with `parent_id`
6. **validate_outputs** - Validate PK and parent references, reject invalid rows
7. **load_structured_tables** - Write CSV outputs and load SQLite
8. **generate_run_report** - Write `run_report_{source}.json`

Source selection is controlled through Airflow Variable `json_normalization_config`  
(example: `configs/ecommerce_orders.yaml`).  
Default value is `configs/ecommerce_orders.yaml`.
