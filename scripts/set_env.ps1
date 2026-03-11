# Variables de entorno para Airflow
# Ejecutar desde la raíz del proyecto: .\scripts\set_env.ps1
$projectRoot = Split-Path -Parent $PSScriptRoot

$env:AIRFLOW_HOME = $projectRoot
$env:AIRFLOW__CORE__DAGS_FOLDER = Join-Path $projectRoot "dags"
$env:AIRFLOW__CORE__LOAD_EXAMPLES = "False"
$env:AIRFLOW__CORE__EXECUTOR = "SequentialExecutor"
$env:AIRFLOW__CORE__XCOM_BACKEND = "airflow.models.xcom.BaseXCom"
$env:PYTHONPATH = $projectRoot

Write-Host "Airflow configurado. AIRFLOW_HOME=$env:AIRFLOW_HOME" -ForegroundColor Green
