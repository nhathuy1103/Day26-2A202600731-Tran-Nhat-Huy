import sqlite3

class ValidationError(Exception):
    """Raised when a request cannot be safely executed."""
    pass


class SQLiteAdapter:
    """
    Adapter for interacting with SQLite safely.
    Handles connections, schema introspection, querying, inserting, and aggregating data.
    """
    ALLOWED_OPERATORS = {
        "eq": "=", 
        "ne": "!=", 
        "lt": "<", 
        "lte": "<=", 
        "gt": ">", 
        "gte": ">=", 
        "like": "LIKE",
        "in": "IN"
    }
    ALLOWED_METRICS = {"count", "avg", "sum", "min", "max"}

    def __init__(self, db_path="lab.db"):
        self.db_path = db_path

    def connect(self):
        """Return sqlite connection with row_factory enabled"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def list_tables(self):
        """Query sqlite_master and return non-internal tables"""
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            return [row["name"] for row in cursor.fetchall()]

    def get_table_schema(self, table):
        """Run PRAGMA table_info(table) and normalize result"""
        tables = self.list_tables()
        if table not in tables:
            raise ValidationError(f"Unknown table: {table}")
            
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({table})")
            return [dict(row) for row in cursor.fetchall()]

    def _validate_table_and_columns(self, table, columns=None):
        """Validates that a table exists and specified columns exist within it."""
        tables = self.list_tables()
        if table not in tables:
            raise ValidationError(f"Unknown table: {table}")
            
        if columns is not None:
            schema = self.get_table_schema(table)
            valid_cols = {col["name"] for col in schema}
            for col in columns:
                if col not in valid_cols:
                    raise ValidationError(f"Unknown column: {col} in table {table}")

    def _build_where(self, filters):
        """Builds a parameterized WHERE clause from filters list of dicts or tuples"""
        if not filters:
            return "", []
            
        clauses = []
        params = []
        for f in filters:
            # Handle both dictionary and tuple formats for filters
            if isinstance(f, dict):
                col = f.get("column")
                op = f.get("operator", "eq")
                val = f.get("value")
            else:
                if len(f) == 3:
                    col, op, val = f
                else:
                    col, val = f
                    op = "eq"
                
            if op not in self.ALLOWED_OPERATORS:
                raise ValidationError(f"Unsupported operator: {op}")
                
            if op == "in":
                if not isinstance(val, (list, tuple)):
                    raise ValidationError(f"Value for 'in' operator must be a list")
                placeholders = ", ".join(["?"] * len(val))
                clauses.append(f"{col} IN ({placeholders})")
                params.extend(val)
            else:
                clauses.append(f"{col} {self.ALLOWED_OPERATORS[op]} ?")
                if op == "like":
                    params.append(f"%{val}%")
                else:
                    params.append(val)
                
        return " WHERE " + " AND ".join(clauses), params

    def search(self, table, columns=None, filters=None, limit=20, offset=0, order_by=None, descending=False):
        """Execute search with validation and parameterized variables"""
        self._validate_table_and_columns(table, columns)
        
        # Validate columns in filters
        if filters:
            filter_cols = [f.get("column") if isinstance(f, dict) else f[0] for f in filters]
            self._validate_table_and_columns(table, filter_cols)
            
        # Validate order_by
        if order_by:
            self._validate_table_and_columns(table, [order_by])

        select_cols = "*" if not columns else ", ".join(columns)
        
        where_clause, params = self._build_where(filters)
        
        query = f"SELECT {select_cols} FROM {table}{where_clause}"
        
        if order_by:
            direction = "DESC" if descending else "ASC"
            query += f" ORDER BY {order_by} {direction}"
            
        query += f" LIMIT ? OFFSET ?"
        search_params = list(params)
        search_params.extend([limit, offset])
        
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, search_params)
            rows = [dict(row) for row in cursor.fetchall()]
            
            # Pagination metadata
            count_query = f"SELECT COUNT(*) as count FROM {table}{where_clause}"
            cursor.execute(count_query, params)
            total = cursor.fetchone()["count"]
            
            return {
                "data": rows,
                "metadata": {
                    "total": total,
                    "limit": limit,
                    "offset": offset,
                    "has_more": offset + len(rows) < total
                }
            }

    def insert(self, table, values):
        """Insert rows securely using parameterized queries"""
        if not values:
            raise ValidationError("Values dictionary cannot be empty")
            
        self._validate_table_and_columns(table, list(values.keys()))
        
        cols = ", ".join(values.keys())
        placeholders = ", ".join(["?"] * len(values))
        params = list(values.values())
        
        query = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
        
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            
            inserted_id = cursor.lastrowid
            
            # Ensure we fetch back the row to confirm insertion and return generated fields (like ID)
            if "id" not in values:
                cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (inserted_id,))
            else:
                # If they provided an ID or if we can't rely on 'id' being the primary key, 
                # we just return what we have (simplified for this lab)
                cursor.execute(f"SELECT * FROM {table} WHERE _rowid_ = ?", (inserted_id,))
                
            return dict(cursor.fetchone())

    def aggregate(self, table, metric, column=None, filters=None, group_by=None):
        """Run aggregate queries like count, sum, min, max, avg"""
        if metric.lower() not in self.ALLOWED_METRICS:
            raise ValidationError(f"Unsupported metric: {metric}. Allowed: {', '.join(self.ALLOWED_METRICS)}")
            
        self._validate_table_and_columns(table)
        
        if column:
            self._validate_table_and_columns(table, [column])
        elif metric.lower() != "count":
            raise ValidationError(f"Column must be specified for metric: {metric}")
            
        if group_by:
            self._validate_table_and_columns(table, [group_by])
            
        if filters:
            filter_cols = [f.get("column") if isinstance(f, dict) else f[0] for f in filters]
            self._validate_table_and_columns(table, filter_cols)

        where_clause, params = self._build_where(filters)
        
        agg_expr = "*" if column is None and metric.lower() == "count" else column
        
        if group_by:
            query = f"SELECT {group_by}, {metric.upper()}({agg_expr}) as result FROM {table}{where_clause} GROUP BY {group_by}"
        else:
            query = f"SELECT {metric.upper()}({agg_expr}) as result FROM {table}{where_clause}"
            
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
