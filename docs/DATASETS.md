# Sample Dataset

This repository ships with one official sample source under `data/raw/`.

---

## ecommerce_orders

**Config:** `configs/ecommerce_orders.yaml`

| File                     | Records | Notes                                              |
| ------------------------ | ------- | -------------------------------------------------- |
| `orders_2026_03_01.json` | 3       | Valid ecommerce orders with nested objects + items |
| `orders_2026_03_02.json` | 4       | Includes invalid examples for validation testing   |

**Main fields**

- `order_id` - logical primary key
- `customer` - object -> flattened (`customer_id`, `customer_name`, ...)
- `shipping_address` - object -> flattened
- `payment` - object -> flattened
- `items` - array -> exploded into `orders_items`
