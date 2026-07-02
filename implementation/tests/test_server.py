import pytest
import os
from db import SQLiteAdapter, ValidationError
import init_db

@pytest.fixture
def adapter(tmp_path):
    db_path = str(tmp_path / "test_pytest.db")
    init_db.create_database(db_path)
    adapter = SQLiteAdapter(db_path)
    yield adapter
    # Let pytest clean up the tmp_path automatically

def test_search_valid(adapter):
    res = adapter.search("students", limit=1)
    assert len(res["data"]) == 1
    assert res["metadata"]["total"] == 5
    
def test_search_filter(adapter):
    res = adapter.search("students", filters=[{"column": "cohort", "operator": "eq", "value": "A1"}])
    assert len(res["data"]) == 3
    for row in res["data"]:
        assert row["cohort"] == "A1"

def test_search_invalid_table(adapter):
    with pytest.raises(ValidationError):
        adapter.search("unknown_table")

def test_insert_valid(adapter):
    res = adapter.insert("courses", {"title": "Test Course", "credits": 2})
    assert res["title"] == "Test Course"
    assert res["credits"] == 2
    assert "id" in res
    
def test_insert_invalid_column(adapter):
    with pytest.raises(ValidationError):
        adapter.insert("courses", {"title": "X", "unknown": "Y"})

def test_aggregate_count(adapter):
    res = adapter.aggregate("students", "count")
    assert res[0]["result"] == 5

def test_aggregate_group_by(adapter):
    res = adapter.aggregate("students", "count", group_by="cohort")
    assert len(res) == 2
    # Expect A1: 3, B2: 2
    for r in res:
        if r["cohort"] == "A1":
            assert r["result"] == 3
        elif r["cohort"] == "B2":
            assert r["result"] == 2

def test_aggregate_invalid_metric(adapter):
    with pytest.raises(ValidationError):
        adapter.aggregate("students", "unknown_metric", "id")

def test_schema_fetching(adapter):
    schema = adapter.get_table_schema("enrollments")
    columns = [col["name"] for col in schema]
    assert "id" in columns
    assert "student_id" in columns
    assert "course_id" in columns
