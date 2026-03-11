# Schema de la configuración

Los archivos YAML en `configs/` definen cómo procesar cada tipo de JSON: qué aplanar, qué explotar, nombres de tablas.

---

## Formato general

```yaml
source_name: <string> # obligatorio
root_table: <string> # obligatorio
primary_key: <string> # obligatorio

flatten_fields: # lista de strings, puede estar vacía
  - campo1
  - campo2

explode_fields: # lista de strings, puede estar vacía
  - campo_array

output: # opcional
  write_processed_csv: true
  load_to_sqlite: true
```

---

## Campos obligatorios

| Campo            | Tipo         | Descripción                                                                                  |
| ---------------- | ------------ | -------------------------------------------------------------------------------------------- |
| `source_name`    | string       | Identificador único de la fuente. Usado en reportes y logs.                                  |
| `root_table`     | string       | Nombre de la tabla principal donde se cargan los datos flatteneados.                         |
| `primary_key`    | string       | Campo que actúa como clave primaria en la tabla root y como `parent_id` en las tablas hijas. |
| `flatten_fields` | list[string] | Campos tipo dict que se aplastan como columnas en `root_table`.                              |
| `explode_fields` | list[string] | Campos tipo list que se explotan en tablas hijas.                                            |

---

## Campo opcional: `output`

| Clave                 | Tipo | Default | Descripción                                                            |
| --------------------- | ---- | ------- | ---------------------------------------------------------------------- |
| `write_processed_csv` | bool | `true`  | Si se persiste el resultado procesado en CSV antes de cargar a SQLite. |
| `load_to_sqlite`      | bool | `true`  | Si se cargan las tablas generadas en SQLite.                           |

---

## Reglas de interpretación

### `flatten_fields`

- Son campos de tipo **objeto/dict** en el JSON.
- Se convierten en columnas planas con prefijo del campo.
- Ejemplo: `customer` con `{id: 1, name: "Ana"}` → columnas `customer_id`, `customer_name`.

### `explode_fields`

- Son campos de tipo **lista/array** en el JSON.
- Cada elemento del array genera una fila en una **tabla hija**.
- La tabla hija se nombra: `{root_table}_{nombre_campo}` (ej: `orders_items`).
- Cada fila incluye `parent_id` con el valor de `primary_key` del registro padre.

### `primary_key`

- Identifica de forma única cada registro en la tabla root.
- Se usa como `parent_id` en las tablas hijas para mantener la relación.

---

## Ejemplos

Hay dos configs de ejemplo: `configs/ecommerce_orders.yaml` (con flatten y explode) y `configs/user_events.yaml` (estructura plana).
