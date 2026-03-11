# Alcance V1 — Pipeline JSON Normalization

## Objetivo

Construir una versión sólida, clara y terminable del pipeline de normalización de JSON.

---

## Qué incluye la V1

| Capacidad            | Descripción                                      |
| -------------------- | ------------------------------------------------ |
| **Input**            | Archivos JSON locales                            |
| **Configuración**    | YAML o JSON                                      |
| **Transformaciones** | Flatten de nested dicts                          |
| **Arrays**           | Explosión de arrays de primer nivel configurados |
| **Output**           | Carga a SQLite                                   |
| **Reportes**         | Schema report                                    |
| **Orquestación**     | Apache Airflow                                   |

---

## Qué NO incluye la V1

| Excluido                                         | Razón                                   |
| ------------------------------------------------ | --------------------------------------- |
| Inferencia automática total de modelo relacional | Modelo explícito vía configuración      |
| Arrays anidados (array dentro de array)          | Estructuras complejas quedan fuera      |
| PostgreSQL                                       | Solo SQLite en V1                       |
| Docker obligatorio                               | Opcional                                |
| UI                                               | Sin interfaz gráfica                    |
| Streaming                                        | Procesamiento batch únicamente          |
| LLMs                                             | Sin integración con modelos de lenguaje |

---

## Criterio

Priorizar algo que funcione bien y se pueda cerrar, antes que agregar más features.
