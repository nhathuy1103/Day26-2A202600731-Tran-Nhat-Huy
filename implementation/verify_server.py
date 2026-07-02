import os
import json
from db import SQLiteAdapter, ValidationError
import init_db

def test_db():
    print("=== Testing Database Adapter ===")
    
    db_path = "lab_test.db"
    init_db.create_database(db_path)
    
    adapter = SQLiteAdapter(db_path)
    
    print("\n1. list_tables()")
    tables = adapter.list_tables()
    print("Tables:", tables)
    assert set(tables) == {"students", "courses", "enrollments"}
    
    print("\n2. get_table_schema('students')")
    schema = adapter.get_table_schema("students")
    print("Schema:", json.dumps(schema, indent=2))
    assert len(schema) == 4
    
    print("\n3. search(students, limit=2)")
    result = adapter.search("students", limit=2)
    print("Search Result:", json.dumps(result, indent=2))
    assert len(result["data"]) == 2
    assert result["metadata"]["total"] == 5
    
    print("\n4. search(students) with filter")
    result = adapter.search("students", filters=[{"column": "cohort", "operator": "eq", "value": "A1"}])
    print("Search Result (A1):", json.dumps(result, indent=2))
    assert len(result["data"]) == 3
    
    print("\n5. insert(students)")
    inserted = adapter.insert("students", {"name": "Test User", "cohort": "C3", "score": 100.0})
    print("Inserted:", inserted)
    assert inserted["name"] == "Test User"
    assert inserted["id"] is not None
    
    print("\n6. aggregate(students, avg, score)")
    agg_result = adapter.aggregate("students", "avg", "score")
    print("Aggregate Result:", json.dumps(agg_result, indent=2))
    assert len(agg_result) == 1
    
    print("\n7. aggregate(students, avg, score, group_by=cohort)")
    agg_result_grouped = adapter.aggregate("students", "avg", "score", group_by="cohort")
    print("Grouped Aggregate:", json.dumps(agg_result_grouped, indent=2))
    assert len(agg_result_grouped) > 0
    
    print("\n8. error handling")
    try:
        adapter.search("unknown_table")
        assert False, "Should have raised ValidationError"
    except ValidationError as e:
        print("Caught expected validation error:", e)

    try:
        adapter.search("students", filters=[{"column": "unknown_col", "operator": "eq", "value": "x"}])
        assert False, "Should have raised ValidationError"
    except ValidationError as e:
        print("Caught expected validation error:", e)

    print("\n=== ALL TESTS PASSED ===")
    
    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)

if __name__ == "__main__":
    test_db()
