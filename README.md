# Airflow JSON Normalization Pipeline

Pipeline batch para normalizar JSON anidados y cargarlos en SQLite. Orquestado con Apache Airflow y configurable por YAML — el mismo código procesa distintos tipos de datos según la configuración que le pases.

## Qué hace

1. Lee archivos JSON desde una carpeta de entrada
2. Aplana objetos anidados (ej. `customer.name` → `customer_name`)
3. Convierte arrays en tablas hijas (ej. `items` → tabla `orders_items`)
4. Valida los datos y los carga en SQLite
5. Genera reportes de schema y métricas de la corrida

Todo esto se define en archivos YAML: `source_name`, `primary_key`, qué campos flattenear, qué arrays explotar. Sin cambiar código podés agregar nuevos tipos de JSON.

## Estado actual

- ✅ Estructura del proyecto y documentación
- ✅ Config loader (carga y valida YAML)
- ✅ Datos demo (ecommerce_orders, user_events)
- ✅ Setup con WSL2 + Airflow standalone
- ✅ Extract (listar, leer, normalizar JSON)
- ✅ Schema inspector (análisis y reporte de schema)
- ✅ Flatten (objetos anidados → columnas planas)
- ✅ Explode (arrays → tablas hijas con parent_id)
- ✅ Transform (orquestación flatten + explode)
- 🔲 Validate (verificar PK, unicidad)
- 🔲 Load (carga a SQLite, CSV)
- 🔲 DAG completo con todas las tareas

## Estructura

```
├── dags/               DAG de Airflow
├── src/                Módulos del pipeline (config_loader, extract, flatten, etc.)
├── configs/            YAML por fuente (ecommerce_orders, user_events)
├── data/
│   ├── raw/            JSON de entrada
│   ├── processed/      Resultados intermedios
│   ├── reports/        Reportes generados
│   └── rejected/       Registros que fallan validación
├── docs/               Documentación (schema de config, datasets)
├── scripts/            set_env para WSL y PowerShell
├── tests/              Tests del config_loader
└── sql/                Schemas SQL
```

## Cómo correrlo

En Windows hace falta WSL2 porque Airflow usa módulos Unix que no existen nativos. Pasos completos en [SETUP.md](SETUP.md).

Resumen rápido (dentro de Ubuntu):

```bash
cd /ruta/a/airflow-json-normalization-pipeline
source .venv/bin/activate
source scripts/set_env.sh
airflow standalone
```

Luego abrir http://localhost:8080 (usuario `admin`, contraseña `admin`).

## Tests

```bash
source .venv/bin/activate
pytest -v
```

## Documentación

- [SETUP.md](SETUP.md) — Instalación paso a paso (WSL2, venv, Airflow)
- [ARCHITECTURE.md](ARCHITECTURE.md) — Flujo del pipeline y contrato de entrada/salida
- [SCOPE_V1.md](SCOPE_V1.md) — Qué incluye y qué no la V1
- [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) — Schema de los archivos YAML
- [docs/DATASETS.md](docs/DATASETS.md) — Datos demo y estructura
