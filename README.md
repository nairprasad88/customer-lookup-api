# Customer Lookup API — Databricks App

A lightweight REST API deployed as a **Databricks App** that queries customer data from a DBSQL Warehouse and returns results as JSON.

## Architecture

```
Client  ──HTTP──▶  Databricks App (FastAPI/Uvicorn)  ──SQL──▶  DBSQL Warehouse
                                                                  │
                                                      paranoid_classic_catalog
                                                          .droid.customer
```

The app uses the **Databricks SDK** `WorkspaceClient` for authentication. When deployed as a Databricks App, it automatically uses the app's service principal credentials — no tokens or secrets to manage.

## Files

| File | Purpose |
|---|---|
| `app.py` | FastAPI application with API endpoints and query logic |
| `config.yaml` | Parameterized configuration (warehouse, table, columns, API metadata) |
| `app.yaml` | Databricks App deployment descriptor |
| `requirements.txt` | Python dependencies |

## API Endpoints

### `GET /`
Health check.

**Response:**
```json
{"status": "ok", "service": "Customer Lookup API"}
```

### `GET /customer?customer_key=<int>`
Look up a single customer by key.

**Parameters:**
| Parameter | Type | Required | Description |
|---|---|---|---|
| `customer_key` | int | Yes | The customer key to look up |

**Response (200):**
```json
{
  "customer": {
    "c_custkey": "42",
    "c_name": "Customer#000000042",
    "c_address": "123 Main St"
  }
}
```

**Response (404):**
```json
{"detail": "Customer not found"}
```


## Configuration

All configurable values live in `config.yaml`:

```yaml
catalog: "<>>"      # Unity Catalog name
schema: "<>"                          # Schema name
table: "<>"                        # Table name
customer_key_column: "<>"         # Column used for lookup
columns:                                 # Columns returned in API responses
  - "<>"
  - "<>"
  - "<>"
```

The `WAREHOUSE_ID` can be overridden via the environment variable set in `app.yaml`.

## Deployment

### Deploy to Databricks

```bash
# From the project directory
databricks apps create customer-lookup-api --profile=fe-vm-paranoid-classic
databricks apps deploy customer-lookup-api --source-code-path . --profile=fe-vm-paranoid-classic
```

The app needs the **SQL Warehouse** resource. Grant the app's service principal `CAN USE` permission on the warehouse and `USE CATALOG` / `USE SCHEMA` / `SELECT` on the table.

### Local Development

```bash
pip install -r requirements.txt
export DATABRICKS_HOST=https://fevm-paranoid-classic.cloud.databricks.com
# Ensure you have valid auth (databricks auth login or token)
uvicorn app:app --reload --port 8000
```

Then test:
```bash
curl "http://localhost:8000/customer?customer_key=42"
curl "http://localhost:8000/customers?limit=5"
```

## Swagger UI

When running, interactive API docs are available at `/docs` (Swagger UI) and `/redoc` (ReDoc).
