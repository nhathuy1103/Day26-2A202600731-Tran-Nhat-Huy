from fastmcp import FastMCP
from db import SQLiteAdapter, ValidationError
import json
import os

# Ensure the database exists or create it
DB_PATH = "lab.db"
if not os.path.exists(DB_PATH):
    import init_db
    init_db.create_database(DB_PATH)

adapter = SQLiteAdapter(DB_PATH)

mcp = FastMCP("SQLite Lab MCP Server")

@mcp.tool(name="search", description="Search rows in a database table with filters, ordering, and pagination.")
def search(table: str, columns: list[str] = None, filters: list[dict] = None, limit: int = 20, offset: int = 0, order_by: str = None, descending: bool = False) -> str:
    """
    Search for records in a table.
    - table: Name of the table.
    - columns: List of columns to return (defaults to all).
    - filters: List of dictionaries e.g. [{"column": "name", "operator": "eq", "value": "Alice"}].
    - limit: Max rows to return.
    - offset: Rows to skip.
    - order_by: Column to sort by.
    - descending: True to sort descending.
    """
    try:
        result = adapter.search(table, columns, filters, limit, offset, order_by, descending)
        return json.dumps(result, indent=2)
    except ValidationError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)

@mcp.tool(name="insert", description="Insert a new row into a database table.")
def insert(table: str, values: dict) -> str:
    """
    Insert a row into a table.
    - table: Name of the table.
    - values: Dictionary of column to value mappings.
    """
    try:
        result = adapter.insert(table, values)
        return json.dumps({"inserted": result}, indent=2)
    except ValidationError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)

@mcp.tool(name="aggregate", description="Run an aggregate query (count, avg, sum, min, max) on a database table.")
def aggregate(table: str, metric: str, column: str = None, filters: list[dict] = None, group_by: str = None) -> str:
    """
    Perform an aggregation on a table.
    - table: Name of the table.
    - metric: One of 'count', 'avg', 'sum', 'min', 'max'.
    - column: The column to aggregate (required for all metrics except count).
    - filters: Optional list of dictionaries for filtering before aggregation.
    - group_by: Optional column name to group results by.
    """
    try:
        result = adapter.aggregate(table, metric, column, filters, group_by)
        return json.dumps(result, indent=2)
    except ValidationError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)

@mcp.resource("schema://database")
def database_schema() -> str:
    """Resource returning the full database schema."""
    try:
        tables = adapter.list_tables()
        schema = {}
        for table in tables:
            schema[table] = adapter.get_table_schema(table)
        return json.dumps(schema, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Error retrieving database schema: {str(e)}"}, indent=2)

@mcp.resource("schema://table/{table_name}")
def table_schema(table_name: str) -> str:
    """Resource returning the schema for a specific table."""
    try:
        schema = adapter.get_table_schema(table_name)
        return json.dumps(schema, indent=2)
    except ValidationError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)

if __name__ == "__main__":
    mcp.run()
