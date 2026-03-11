#!/bin/bash
# Variables de entorno para Airflow (WSL2/Linux)
# Ejecutar desde la raíz del proyecto: source scripts/set_env.sh
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

export AIRFLOW_HOME="$PROJECT_ROOT"
export AIRFLOW__CORE__DAGS_FOLDER="$AIRFLOW_HOME/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES="False"
export AIRFLOW__CORE__EXECUTOR="SequentialExecutor"
export AIRFLOW__CORE__XCOM_BACKEND="airflow.models.xcom.BaseXCom"
export PYTHONPATH="$AIRFLOW_HOME"

echo "Airflow configurado. AIRFLOW_HOME=$AIRFLOW_HOME"
