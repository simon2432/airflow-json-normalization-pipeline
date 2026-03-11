# Setup

Este proyecto corre en **WSL2 + Ubuntu**. Airflow no anda en Windows nativo porque usa módulos Unix (`pwd`, etc.). Si ya tenés WSL con Ubuntu, el setup es bastante directo.

---

## Resumen del setup

| Paso | Acción                                                                                         |
| ---- | ---------------------------------------------------------------------------------------------- |
| 1    | Instalamos Python 3.12 (Airflow 2.10 no es compatible con Python 3.13)                         |
| 2    | Usamos WSL2 con Ubuntu (Airflow falla en PowerShell por módulos Unix)                          |
| 3    | Instalamos `python3`, `pip` y `venv` en Ubuntu                                                 |
| 4    | Creamos un venv con Python 3.12                                                                |
| 5    | Instalamos `apache-airflow`, `PyYAML`, `pytest`                                                |
| 6    | Configuramos variables de entorno (`AIRFLOW_HOME`, `SequentialExecutor`, `XCOM_BACKEND`, etc.) |
| 7    | Corregimos line endings del script `set_env.sh` (CRLF → LF) para WSL                           |
| 8    | Inicializamos la DB de Airflow y creamos el usuario `admin`                                    |
| 9    | Ejecutamos `airflow standalone` y accedimos a `http://localhost:8080`                          |

---

## Primera vez — Setup completo

> **Requisitos:** Windows con WSL2. Python 3.10, 3.11 o 3.12 (evitar 3.13).

### 1. Verificar WSL2

En **PowerShell**:

```powershell
wsl --version
wsl -l -v
```

Si Ubuntu aparece como WSL1: `wsl --set-version Ubuntu 2`

### 2. Limpiar archivos previos (opcional)

Si tenés restos de intentos anteriores en PowerShell:

```powershell
cd C:\ruta\a\tu\proyecto\airflow-json-normalization-pipeline
Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue
Remove-Item airflow.db -ErrorAction SilentlyContinue
Remove-Item airflow.cfg -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force logs -ErrorAction SilentlyContinue
Remove-Item webserver_config.py -ErrorAction SilentlyContinue
Remove-Item standalone_admin_password.txt -ErrorAction SilentlyContinue
```

### 3. Abrir Ubuntu e instalar Python (solo la primera vez)

Abrí **Ubuntu** desde el menú inicio de Windows.

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

### 4. Ir al proyecto y crear el venv

> En WSL, `C:\` se accede como `/mnt/c/`. Si clonaste en otra ubicación, ajustá la ruta.

```bash
cd /mnt/c/ruta/a/tu/proyecto/airflow-json-normalization-pipeline
```

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 5. Instalar dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

(La instalación de Airflow puede tardar varios minutos.)

### 6. Corregir line endings del script (si es necesario)

Si al ejecutar `source scripts/set_env.sh` ves errores como `: command not found` o `\r` en rutas:

```bash
sed -i 's/\r$//' scripts/set_env.sh
```

### 7. Cargar variables de entorno

```bash
source scripts/set_env.sh
```

### 8. Inicializar Airflow (solo la primera vez)

```bash
airflow db init
airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@localhost
```

### 9. Ejecutar Airflow

```bash
airflow standalone
```

### 10. Acceder a la UI

Abrí en el navegador de Windows: **http://localhost:8080**

- Usuario: `admin`
- Contraseña: `admin`

Para detener Airflow: `Ctrl+C` en la terminal de Ubuntu.

---

## Cada vez que volvés al proyecto

Solo necesitás estos pasos:

1. **Abrir Ubuntu** (menú inicio de Windows)
2. **Ir al proyecto, activar venv y cargar variables:**

```bash
cd /ruta/a/airflow-json-normalization-pipeline
source .venv/bin/activate
source scripts/set_env.sh
```

3. **Levantar Airflow:**

```bash
airflow standalone
```

4. **Abrir** http://localhost:8080 en el navegador

5. **Para detener:** `Ctrl+C` en la terminal

---

## Variables de entorno (scripts incluidos)

El script `scripts/set_env.sh` configura:

| Variable                       | Valor                          | Propósito                             |
| ------------------------------ | ------------------------------ | ------------------------------------- |
| `AIRFLOW_HOME`                 | Raíz del proyecto              | Donde Airflow guarda DB, config, logs |
| `AIRFLOW__CORE__DAGS_FOLDER`   | `$AIRFLOW_HOME/dags`           | Carpeta de DAGs                       |
| `AIRFLOW__CORE__LOAD_EXAMPLES` | `False`                        | No cargar DAGs de ejemplo             |
| `AIRFLOW__CORE__EXECUTOR`      | `SequentialExecutor`           | Requerido para SQLite                 |
| `AIRFLOW__CORE__XCOM_BACKEND`  | `airflow.models.xcom.BaseXCom` | Evita errores con Airflow 3.x         |
| `PYTHONPATH`                   | Raíz del proyecto              | Para que el DAG importe `src`         |

---

## Troubleshooting

| Problema                                                   | Solución                                                                        |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------- |
| `: command not found` al hacer `source scripts/set_env.sh` | Ejecutá: `sed -i 's/\r$//' scripts/set_env.sh` (line endings Windows)           |
| `ModuleNotFoundError: fcntl` / `pwd`                       | Estás en PowerShell en vez de WSL. Usá Ubuntu.                                  |
| `airflow standalone` falla en Windows                      | Airflow no soporta Windows nativo. Usá WSL2.                                    |
| `BaseXCom is not a subclass of BaseXCom`                   | Python 3.13 no es compatible. Usá Python 3.10, 3.11 o 3.12.                     |
| `cannot use SQLite with LocalExecutor`                     | Ejecutá `source scripts/set_env.sh` antes (define SequentialExecutor).          |
| El DAG no aparece en la UI                                 | Esperá 30 s o más; el scheduler escanea periódicamente.                         |
| Puerto 8080 ocupado                                        | `export AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8081` antes de `airflow standalone` |

---

## Rutas en WSL

Las unidades de Windows se montan en `/mnt/<letra>/`:

- `C:\Users\fulanito\proyectos\airflow-pipeline` → `/mnt/c/Users/fulanito/proyectos/airflow-pipeline`
- `D:\repos\airflow-pipeline` → `/mnt/d/repos/airflow-pipeline`
