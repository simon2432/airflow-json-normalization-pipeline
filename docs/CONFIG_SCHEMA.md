# Configuration Schema

YAML files in `configs/` define how each source is processed: which fields are flattened,
which arrays are exploded, and how output is written.

---

## General format

```yaml
source_name: <string> # required
root_table: <string> # required
primary_key: <string> # required

flatten_fields: # optional list[string], defaults to []
  - field1
  - field2

explode_fields: # optional list[string], defaults to []
  - array_field

output: # optional
  write_processed_csv: true
  load_to_sqlite: true
```

---

## Main fields

| Field            | Type         | Description                                                          |
| ---------------- | ------------ | -------------------------------------------------------------------- |
| `source_name`    | string       | Source identifier used for input folder, reports, and rejected paths |
| `root_table`     | string       | Root table name in CSV/SQLite outputs                                |
| `primary_key`    | string       | Logical PK for root rows and source for child `parent_id`            |
| `flatten_fields` | list[string] | Optional dict fields to flatten into prefixed columns                |
| `explode_fields` | list[string] | Optional array fields to explode into child tables                   |

---

## Optional `output` block

| Key                   | Type | Default | Description                          |
| --------------------- | ---- | ------- | ------------------------------------ |
| `write_processed_csv` | bool | `true`  | Write processed tables to CSV        |
| `load_to_sqlite`      | bool | `true`  | Load processed tables into SQLite DB |

---

## Interpretation rules

### `flatten_fields`

- Each field should contain an object/dict.
- Nested keys are flattened with a prefix.
- Example: `customer: {id: 1, name: "Ana"}` -> `customer_id`, `customer_name`.

### `explode_fields`

- Each field should contain an array/list.
- Every array item becomes one row in a child table.
- Child table naming rule: `{root_table}_{field}` (example: `orders_items`).
- Each child row includes `parent_id` from the root `primary_key`.

### `primary_key`

- Must uniquely identify root rows after validation.
- Is used to preserve parent-child relationships.

---

## Included example

The repository includes one official config example: `configs/ecommerce_orders.yaml`.
