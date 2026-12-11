"""
Unit tests for TableSage API
"""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from app.main import app
import io
import pandas as pd


client = TestClient(app)


@pytest.fixture
def sample_csv():
    """Create a sample CSV for testing"""
    data = {
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'age': [25, 30, 35, 28, 32],
        'salary': [50000, 60000, 75000, 55000, 65000],
        'department': ['HR', 'IT', 'IT', 'HR', 'Finance']
    }
    df = pd.DataFrame(data)
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    return csv_buffer.getvalue().encode()


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.parametrize("filename", ["test.csv", "test.CSV", "test.CsV"])
def test_upload_csv(sample_csv, filename):
    """Test CSV upload"""
    response = client.post(
        "/upload",
        files={"file": (filename, sample_csv, "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert "dataset_id" in data
    assert data["filename"] == filename
    assert data["rows"] == 5
    assert data["columns"] == 5


def test_upload_invalid_file():
    """Test upload with invalid file type"""
    response = client.post(
        "/upload",
        files={"file": ("test.txt", b"not a csv", "text/plain")}
    )
    assert response.status_code == 400


def test_profile_endpoint(sample_csv):
    """Test profiling endpoint"""
    # First upload
    upload_response = client.post(
        "/upload",
        files={"file": ("test.csv", sample_csv, "text/csv")}
    )
    dataset_id = upload_response.json()["dataset_id"]
    
    # Then profile
    response = client.get(f"/profile/{dataset_id}")
    assert response.status_code == 200
    data = response.json()
    assert "summary" in data
    assert "columns" in data
    assert len(data["columns"]) == 5


@pytest.mark.parametrize(("csv_data", "expected"), [
    ("a,b,c\n1,2,4\n2,4,4\n3,6,4\n", {"a": 1.0, "b": 1.0, "c": None}),
    ("a,b\n1,2\n", {"a": None, "b": None}),
    ("a,b\n1,\n2,\n,3\n,4\n", {"a": 1.0, "b": None}),
])
def test_profile_with_undefined_correlations(csv_data, expected):
    upload = client.post("/upload", files={"file": ("sample.csv", csv_data, "text/csv")})
    upload.raise_for_status()
    response = client.get(f"/profile/{upload.json()['dataset_id']}")
    response.raise_for_status()
    assert response.json()["correlations"]["a"] == expected


@pytest.mark.parametrize("ids, expected", [
    (["001", "1"], 0),
    (["001", "1", "001"], 1),
    (["NA", "", "NA"], 1),
])
def test_duplicate_counts_use_original_csv_fields(ids, expected):
    csv_data = "id,label\n" + "".join(f"{value},A\n" for value in ids)
    upload = client.post("/upload", files={"file": ("ids.csv", csv_data, "text/csv")})
    upload.raise_for_status()
    dataset_id = upload.json()["dataset_id"]

    profile = client.get(f"/profile/{dataset_id}")
    profile.raise_for_status()
    assert profile.json()["summary"]["duplicate_rows"] == expected

    cleaning = client.get(f"/cleaning_suggestions/{dataset_id}")
    cleaning.raise_for_status()
    counts = [issue["affected_rows"] for issue in cleaning.json()["issues"]
              if issue["issue_type"] == "duplicate_rows"]
    assert counts == ([expected] if expected else [])


def test_cleaning_suggestions(sample_csv):
    """Test cleaning suggestions endpoint"""
    # Upload
    upload_response = client.post(
        "/upload",
        files={"file": ("test.csv", sample_csv, "text/csv")}
    )
    dataset_id = upload_response.json()["dataset_id"]
    
    # Get cleaning suggestions
    response = client.get(f"/cleaning_suggestions/{dataset_id}")
    assert response.status_code == 200
    data = response.json()
    assert "issues" in data
    assert "quality_score" in data


def test_schema_llm(sample_csv):
    """Test LLM schema inference endpoint"""
    # Upload
    upload_response = client.post(
        "/upload",
        files={"file": ("test.csv", sample_csv, "text/csv")}
    )
    dataset_id = upload_response.json()["dataset_id"]
    
    # Get schema
    response = client.get(f"/schema_llm/{dataset_id}")
    assert response.status_code == 200
    data = response.json()
    assert "columns" in data
    assert len(data["columns"]) == 5


def test_train_model():
    """Train a regression model using the bundled employee dataset."""
    csv_path = Path(__file__).resolve().parents[2] / "sample_data" / "employees.csv"
    upload_response = client.post(
        "/upload",
        files={"file": (csv_path.name, csv_path.read_bytes(), "text/csv")},
    )
    assert upload_response.status_code == 200
    dataset_id = upload_response.json()["dataset_id"]
    
    # Train model
    response = client.post(
        "/train_model",
        json={
            "dataset_id": dataset_id,
            "target_column": "salary",
            "model_type": "auto"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "metrics" in data
    assert "feature_importances" in data


def test_train_model_rejects_small_datasets(sample_csv):
    upload = client.post("/upload", files={"file": ("small.csv", sample_csv, "text/csv")})
    assert upload.status_code == 200
    response = client.post(
        "/train_model",
        json={"dataset_id": upload.json()["dataset_id"], "target_column": "salary"},
    )
    assert response.status_code == 400
    assert "at least 10 rows" in response.json()["detail"]


def test_chat_endpoint(sample_csv):
    """Test chat interface endpoint"""
    # Upload
    upload_response = client.post(
        "/upload",
        files={"file": ("test.csv", sample_csv, "text/csv")}
    )
    dataset_id = upload_response.json()["dataset_id"]
    
    # Chat
    response = client.post(
        "/chat",
        json={
            "dataset_id": dataset_id,
            "question": "How many rows are in the dataset?"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data


def test_list_datasets(sample_csv):
    """Test list datasets endpoint"""
    # Upload a dataset first
    client.post(
        "/upload",
        files={"file": ("test.csv", sample_csv, "text/csv")}
    )
    
    response = client.get("/datasets")
    assert response.status_code == 200
    data = response.json()
    assert "datasets" in data
    assert "count" in data


def test_dataset_not_found():
    """Test accessing non-existent dataset"""
    response = client.get("/profile/nonexistent_id")
    assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

def test_train_model_missing_target(sample_csv):
    upload = client.post("/upload", files={"file": ("fixture.csv", sample_csv, "text/csv")})
    assert upload.status_code == 200
    response = client.post("/train_model", json={
        "dataset_id": upload.json()["dataset_id"], "target_column": "absent"
    })
    assert response.status_code == 400
    assert "absent" in response.json()["detail"]


@pytest.mark.parametrize(("content", "detail"), [
    (b"x,y\n", "Uploaded CSV file is empty"),
    (b"", "CSV file is empty or invalid"),
    (b'x,y\n"unfinished', "Failed to parse CSV file"),
    (b"name\nCaf\xe9\n", "CSV file must be UTF-8 encoded"),
])
def test_rejected_upload_is_not_stored(content, detail, tmp_path, monkeypatch):
    monkeypatch.setattr("app.utils.UPLOAD_DIR", tmp_path)
    datasets_before = client.get("/datasets").json()

    response = client.post("/upload", files={"file": ("readings.csv", content, "text/csv")})

    assert response.status_code == 400
    assert response.json()["detail"] == detail
    assert list(tmp_path.iterdir()) == []
    assert client.get("/datasets").json() == datasets_before
