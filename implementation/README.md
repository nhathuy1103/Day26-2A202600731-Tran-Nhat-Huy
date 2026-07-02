# SQLite Lab MCP Server

This is the implementation of the Database MCP Server with FastMCP and SQLite for Day 26.

## Features Implemented
- **MCP Server**: FastMCP server with `stdio` transport exposing a SQLite database.
- **Tools**:
  - `search`: Find records with advanced filtering, ordering, and pagination.
  - `insert`: Insert records safely with parameterized queries.
  - `aggregate`: Compute metrics (`count`, `avg`, `sum`, `min`, `max`) with optional grouping.
- **Resources**:
  - `schema://database`: Full database schema.
  - `schema://table/{table_name}`: Dynamic per-table schema template.
- **Safety**: Robust validation to prevent SQL injection, using parameterized queries and strict whitelist checks for table and column names.
- **Verification**: Includes automated tests (`pytest`) and a manual verification script (`verify_server.py`).

## Setup Instructions

1. **Install Dependencies**
   Ensure you have `fastmcp` and `pytest` installed:
   ```bash
   pip install fastmcp pytest
   ```

2. **Initialize Database**
   The database will automatically initialize when starting the server or tests, but you can also manually initialize it:
   ```bash
   cd implementation
   python init_db.py
   ```
   This creates `lab.db` and populates it with tables (`students`, `courses`, `enrollments`) and seed data.

## Testing & Verification

1. **Run Automated Tests**
   ```bash
   cd implementation
   pytest tests/test_server.py -v
   ```

2. **Run Manual Smoke Tests**
   ```bash
   cd implementation
   python verify_server.py
   ```

## Client Configuration

### MCP Inspector
You can use the provided script to start the MCP Inspector:
```bash
cd implementation
./start_inspector.sh
```
*(Or use `npx -y @modelcontextprotocol/inspector python mcp_server.py` on Windows).*

### Antigravity / Gemini CLI
A sample configuration is provided in `mcp_config.json`. To use it in Antigravity or Gemini:

```json
{
  "mcpServers": {
    "sqlite-lab": {
      "command": "python",
      "args": ["/ABSOLUTE/PATH/TO/implementation/mcp_server.py"],
      "timeout": 10000,
      "trust": false
    }
  }
}
```
*Note: Replace `/ABSOLUTE/PATH/TO/` with the actual path to your repository.*

## Example Tool Usage

- **Search**: `search(table="students", filters=[{"column": "cohort", "operator": "eq", "value": "A1"}], order_by="score", descending=True)`
- **Insert**: `insert(table="students", values={"name": "New Student", "cohort": "A1", "score": 90.0})`
- **Aggregate**: `aggregate(table="students", metric="avg", column="score", group_by="cohort")`
- **Resource**: Fetch `schema://table/students` to see the schema definition.
