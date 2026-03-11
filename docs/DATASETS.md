# Datasets demo

JSON de ejemplo para probar el pipeline. Cada carpeta en `data/raw/` corresponde a un tipo de fuente con su config en `configs/`.

---

## ecommerce_orders

**Ubicación:** `data/raw/ecommerce_orders/`

**Config:** `configs/ecommerce_orders.yaml`

| Archivo                  | Registros | Variedad                                                                       |
| ------------------------ | --------- | ------------------------------------------------------------------------------ |
| `orders_2026_03_01.json` | 3         | Arrays de 1, 2 y 3 items; `email` opcional; `shipping_address` faltante en uno |
| `orders_2026_03_02.json` | 4         | 2 válidos + 2 inválidos: `order_id: null`, `items` no es array                 |

**Estructura por registro:**

- `order_id` — clave primaria
- `customer` — objeto a flattenear (id, name, email opcional)
- `shipping_address` — objeto opcional a flattenear (street, city, zip)
- `payment` — objeto a flattenear (method, amount)
- `items` — array a explotar en tabla hija (sku, qty, price)

**Registros inválidos incluidos:**

- Un registro con `order_id: null` (será rechazado por validación de PK)
- Un registro con `items` como string en vez de array (fallará en explode)

---

## user_events

**Ubicación:** `data/raw/user_events/`

**Config:** `configs/user_events.yaml`

| Archivo                  | Registros |
| ------------------------ | --------- |
| `events_2026_03_01.json` | 3         |

**Estructura por registro (plana):**

- `event_id` — clave primaria
- `user_id`, `event_type`, `timestamp`
- Campos opcionales: `page_url`, `element`

Sin nested dicts ni arrays. Demuestra que el pipeline maneja datos planos.
