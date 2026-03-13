# Airflow JSON Normalization Pipeline

Config-driven ETL pipeline that transforms nested JSON files into normalized
SQLite tables. The workflow is orchestrated with Apache Airflow and can also
run as a standalone script.

## What it does

- **Flatten** nested objects into root columns (for example `customer.name` -> `customer_name`)
- **Explode** arrays into child tables with `parent_id` links
- **Validate** PK uniqueness and parent-child integrity
- **Track rejects** with explicit rejection reasons in `data/rejected/.../rejected.json`
- **Generate reports** (`schema_report_*` and `run_report_*`)

## Architecture at a glance

```text
raw JSON -> load_config -> extract -> inspect_schema -> flatten
-> explode -> validate -> write/load -> run_report
```

### Core components

| Component             | Responsibility                                       |
| --------------------- | ---------------------------------------------------- |
| **Extraction**        | Read JSON files from input folder                    |
| **Config loading**    | Load and validate YAML config                        |
| **Schema inspection** | Profile field presence and data types                |
| **Flattening**        | Convert nested objects into flat columns             |
| **Array explode**     | Convert configured arrays into child tables          |
| **Validation**        | Enforce PK and parent-child integrity rules          |
| **DB loading**        | Create and load SQLite tables                        |
| **Reporting**         | Save schema/run reports and rejection counts         |
| **Airflow DAG**       | Orchestrate all stages with retries and task logging |

### Pipeline contract

- **Input:** `.json` files where each file can contain a JSON object or a list of JSON objects.
- **Config:** `source_name`, `root_table`, `primary_key`, `flatten_fields`, `explode_fields`, `output`.
- **Output:** root table, optional child tables, schema report, run report, and execution logs.

## Requirements

- Python 3.10, 3.11, or 3.12
- WSL2 + Ubuntu on Windows for Airflow execution

## Quick install

```bash
cd /mnt/c/path/to/airflow-json-normalization-pipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Quick run (standalone)

```bash
source .venv/bin/activate
python scripts/run_pipeline.py configs/ecommerce_orders.yaml
python scripts/check_db.py
```

Expected output tables:

- `orders`
- `orders_items`
- SQLite DB file: `sql/normalized.db`

Expected report files:

- `data/reports/schema_report_ecommerce_orders.json`
- `data/reports/run_report_ecommerce_orders.json`

## Run with Airflow

First time:

```bash
source .venv/bin/activate
source scripts/set_env.sh
airflow db init
airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@localhost
airflow standalone
```

Then open [http://localhost:8080](http://localhost:8080) (`admin` / `admin`), trigger DAG `json_normalization_pipeline`, and monitor tasks.

To select config at runtime, set Airflow Variable `json_normalization_config`.  
Default fallback is `configs/ecommerce_orders.yaml`.

## Project structure

```text
configs/   # YAML source configs
dags/      # Airflow DAG
data/
  raw/     # Input JSON files
  processed/  # Generated CSV outputs
  reports/    # Schema/run reports
  rejected/   # Rejected rows with reasons
sql/       # SQLite database file (normalized.db)
docs/      # Documentation
scripts/   # CLI helpers
src/       # Pipeline modules
tests/     # Automated tests
```

## Pipeline flow

```text
load_config -> extract_json_files -> inspect_schema -> flatten_root_records
-> explode_nested_arrays -> validate_outputs -> load_structured_tables
-> generate_run_report
```

## YAML configuration example

```yaml
source_name: ecommerce_orders
root_table: orders
primary_key: order_id

flatten_fields:
  - customer
  - shipping_address
  - payment

explode_fields:
  - items

output:
  write_processed_csv: true
  load_to_sqlite: true
```

See [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) for full details.

## Tests

```bash
source .venv/bin/activate
python -m pytest -v
```

## Additional docs

| Document                                       | Description                    |
| ---------------------------------------------- | ------------------------------ |
| [SETUP.md](SETUP.md)                           | Full setup and troubleshooting |
| [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) | YAML schema reference          |
| [docs/DATASETS.md](docs/DATASETS.md)           | Included sample dataset        |

## License

MIT
