# Configurations

Each YAML file defines how one source should be processed.  
Input files must live under `data/raw/{source_name}/`.

| Config                  | Source           | Flatten fields                      | Explode fields |
| ----------------------- | ---------------- | ----------------------------------- | -------------- |
| `ecommerce_orders.yaml` | Ecommerce orders | customer, shipping_address, payment | items          |

To add a new source, create a YAML file here and add matching JSON files to `data/raw/{source_name}/`.
