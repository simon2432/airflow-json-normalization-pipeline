# Arquitectura General — Pipeline JSON Normalization

## Paso 1.1 — Flujo end-to-end

```
raw JSON files
       ↓
load config
       ↓
inspect schema
       ↓
flatten root records
       ↓
explode configured arrays
       ↓
validate outputs
       ↓
load SQL tables
       ↓
generate schema report
```

---

## Paso 1.2 — Componentes del proyecto

| Componente               | Responsabilidad                                           |
| ------------------------ | --------------------------------------------------------- |
| **Extracción**           | Leer archivos JSON desde la carpeta de entrada            |
| **Carga de config**      | Cargar y validar configuración YAML/JSON                  |
| **Inspección de schema** | Analizar estructura de los datos, detectar tipos y campos |
| **Flattening**           | Convertir objetos anidados en columnas planas             |
| **Exploding de arrays**  | Transformar arrays configurados en tablas hijas           |
| **Validación**           | Verificar PK, unicidad, integridad referencial            |
| **Carga a DB**           | Crear tablas y cargar datos en SQLite                     |
| **Reportes**             | Generar schema report y métricas de ejecución             |
| **DAG de Airflow**       | Orquestar todas las etapas del pipeline                   |

---

## Paso 1.3 — Contrato del pipeline

### Entrada

| Regla          | Descripción                                                                 |
| -------------- | --------------------------------------------------------------------------- |
| **Formato**    | Archivos `.json`                                                            |
| **Estructura** | Cada archivo puede contener: un objeto JSON **o** una lista de objetos JSON |

### Configuración

| Campo            | Propósito                                           |
| ---------------- | --------------------------------------------------- |
| `source_name`    | Nombre identificador de la fuente                   |
| `root_table`     | Nombre de la tabla principal                        |
| `primary_key`    | Clave primaria lógica del dataset                   |
| `flatten_fields` | Lista de campos (objetos anidados) a flattenear     |
| `explode_fields` | Lista de campos (arrays) a explotar en tablas hijas |
| `output`         | Opciones: `write_processed_csv`, `load_to_sqlite`   |

Ver [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) para el schema completo.

### Salida

| Elemento              | Descripción                                      |
| --------------------- | ------------------------------------------------ |
| **Tabla principal**   | Una tabla raíz con datos flatteneados            |
| **Tablas hijas**      | Cero o más tablas derivadas de arrays explotados |
| **Schema report**     | Reporte de la estructura detectada/generada      |
| **Logs de ejecución** | Trazas de la corrida del pipeline                |
