# Scripts

| Script                        | Usage                                                                                           |
| ----------------------------- | ----------------------------------------------------------------------------------------------- |
| **run_pipeline.py**           | Run the full pipeline without Airflow. `python scripts/run_pipeline.py [config.yaml]`           |
| **check_db.py**               | Print tables and sample rows from `sql/normalized.db`                                           |
| **generate_schema_report.py** | Generate schema report for one source. `python scripts/generate_schema_report.py [source_name]` |
| **set_env.sh**                | Export Airflow env vars (WSL/Linux). `source scripts/set_env.sh`                                |

## Examples

```bash
# Run pipeline with default config (ecommerce_orders)
python scripts/run_pipeline.py

# Inspect database
python scripts/check_db.py

# Generate schema report for ecommerce_orders
python scripts/generate_schema_report.py ecommerce_orders
```
