import os
import yaml
from fastapi import FastAPI, HTTPException, Query
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementState

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.yaml")

with open(CONFIG_PATH) as f:
    config = yaml.safe_load(f)

WAREHOUSE_ID = os.environ["WAREHOUSE_ID"]
CATALOG = config["catalog"]
SCHEMA = config["schema"]
TABLE = config["table"]
KEY_COL = config["customer_key_column"]
COLUMNS = config["columns"]

# ---------------------------------------------------------------------------
# Databricks client – uses app service principal credentials automatically
# when deployed as a Databricks App, or falls back to local auth (CLI/env).
# ---------------------------------------------------------------------------

w = WorkspaceClient()

# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title=config["api_title"],
    version=config["api_version"],
    description=config["api_description"],
)

def _run_query(sql: str) -> list[dict]:
    """Execute a SQL statement via the Databricks Statement Execution API."""
    resp = w.statement_execution.execute_statement(
        warehouse_id=WAREHOUSE_ID,
        statement=sql,
        wait_timeout="30s",
    )
    if resp.status.state != StatementState.SUCCEEDED:
        raise HTTPException(
            status_code=502,
            detail=f"Query failed: {resp.status.error}",
        )
    columns = [c.name for c in resp.manifest.schema.columns]
    rows = resp.result.data_array or []
    return [dict(zip(columns, row)) for row in rows]


@app.get("/")
def health():
    """Health check endpoint."""
    return {"status": "ok", "service": config["api_title"]}


@app.get("/customer")
def get_customer(
    customer_key: int = Query(..., description="Customer key to look up"),
):
    """Return customer name and address for the given customer key."""
    col_list = ", ".join(COLUMNS)
    fqn = f"{CATALOG}.{SCHEMA}.{TABLE}"
    sql = f"SELECT {col_list} FROM {fqn} WHERE {KEY_COL} = {customer_key}"

    results = _run_query(sql)
    if not results:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"customer": results[0]}
