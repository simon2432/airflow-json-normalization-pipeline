# Detailed Setup

This project is intended to run on **WSL2 + Ubuntu**.  
Apache Airflow is not supported on native Windows.

---

## Setup Summary

| Step | Action                                                      |
| ---- | ----------------------------------------------------------- |
| 1    | Use Python 3.10, 3.11, or 3.12 (avoid 3.13 for Airflow 2.x) |
| 2    | Use WSL2 + Ubuntu for runtime                               |
| 3    | Install `python3`, `pip`, and `venv`                        |
| 4    | Create virtual environment and install dependencies         |
| 5    | Load Airflow environment variables (`scripts/set_env.sh`)   |
| 6    | Initialize Airflow DB and create admin user                 |
| 7    | Run `airflow standalone` and open UI                        |

---

## First-Time Setup

> Requirement: Windows + WSL2 + Ubuntu.

### 1) Verify WSL2

Run in PowerShell:

```powershell
wsl --version
wsl -l -v
```

If Ubuntu is still on WSL1:

```powershell
wsl --set-version Ubuntu 2
```

### 2) Install Python in Ubuntu

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

### 3) Create virtual environment

```bash
cd /mnt/c/path/to/airflow-json-normalization-pipeline
python3 -m venv .venv
source .venv/bin/activate
```

### 4) Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5) Fix line endings (if needed)

If `source scripts/set_env.sh` fails with `\r`-style errors:

```bash
sed -i 's/\r$//' scripts/set_env.sh
```

### 6) Load environment variables

```bash
source scripts/set_env.sh
```

### 7) Initialize Airflow (first run only)

```bash
airflow db init
airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@localhost
```

### 8) Start Airflow

```bash
airflow standalone
```

Open [http://localhost:8080](http://localhost:8080) with:

- user: `admin`
- password: `admin`

---

## Daily Workflow

```bash
cd /mnt/c/path/to/airflow-json-normalization-pipeline
source .venv/bin/activate
source scripts/set_env.sh
airflow standalone
```

---

## Smoke Test (Quickstart)

Use this to validate the repository with the included sample source.

### Sample source

- **Input folder:** `data/raw/ecommerce_orders/`
- **Config file:** `configs/ecommerce_orders.yaml`

### Run locally (without Airflow)

```bash
cd /mnt/c/path/to/airflow-json-normalization-pipeline
source .venv/bin/activate
python scripts/run_pipeline.py configs/ecommerce_orders.yaml
python scripts/check_db.py
```

### Expected outputs

- Root table: `orders`
- Child table: `orders_items`
- SQLite DB file: `sql/normalized.db`
- Schema report: `data/reports/schema_report_ecommerce_orders.json`
- Run report: `data/reports/run_report_ecommerce_orders.json`
- Rejected rows (if any): `data/rejected/ecommerce_orders/rejected.json`

---

## Run Tests

```bash
cd /mnt/c/path/to/airflow-json-normalization-pipeline
source .venv/bin/activate
pytest -q
```

Expected result in a healthy workspace: all tests pass.

---

## Environment Variables

`scripts/set_env.sh` sets:

| Variable                       | Typical value                  | Purpose                         |
| ------------------------------ | ------------------------------ | ------------------------------- |
| `AIRFLOW_HOME`                 | project root                   | Airflow home (DB, logs, config) |
| `AIRFLOW__CORE__DAGS_FOLDER`   | `$AIRFLOW_HOME/dags`           | DAG folder                      |
| `AIRFLOW__CORE__LOAD_EXAMPLES` | `False`                        | Disable Airflow demo DAGs       |
| `AIRFLOW__CORE__EXECUTOR`      | `SequentialExecutor`           | SQLite-compatible executor      |
| `AIRFLOW__CORE__XCOM_BACKEND`  | `airflow.models.xcom.BaseXCom` | Stable local XCom backend       |
| `PYTHONPATH`                   | project root                   | Enables DAG imports from `src`  |

---

## Troubleshooting

| Issue                                           | Fix                                                                        |
| ----------------------------------------------- | -------------------------------------------------------------------------- |
| `: command not found` after `source set_env.sh` | Run `sed -i 's/\r$//' scripts/set_env.sh`                                  |
| `ModuleNotFoundError: fcntl` / `pwd`            | You are in PowerShell; switch to Ubuntu (WSL)                              |
| `airflow standalone` fails on Windows           | Airflow requires Linux/WSL                                                 |
| `BaseXCom is not a subclass of BaseXCom`        | Use Python 3.10-3.12                                                       |
| `cannot use SQLite with LocalExecutor`          | Run `source scripts/set_env.sh` before starting Airflow                    |
| DAG not visible in UI                           | Wait for scheduler refresh (usually up to 30 seconds)                      |
| Port 8080 already in use                        | Set `AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8081` before `airflow standalone` |
