"""
Utility functions for the TableSage backend
"""
import os
import uuid
import hashlib
from pathlib import Path
from typing import Dict, Any
import pandas as pd


# Storage paths
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# In-memory storage for datasets (replace with database in production)
DATASETS: Dict[str, Dict[str, Any]] = {}


def generate_dataset_id(filename: str) -> str:
    """Generate a unique dataset ID"""
    unique_str = f"{filename}_{uuid.uuid4()}"
    return hashlib.md5(unique_str.encode()).hexdigest()[:12]


def save_uploaded_file(file_content: bytes, filename: str) -> str:
    """Save uploaded file and return the path"""
    dataset_id = generate_dataset_id(filename)
    file_path = UPLOAD_DIR / f"{dataset_id}_{filename}"
    
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    return str(file_path), dataset_id


def load_dataset(dataset_id: str) -> pd.DataFrame:
    """Load a dataset from storage"""
    if dataset_id not in DATASETS:
        raise ValueError(f"Dataset {dataset_id} not found")
    
    file_path = DATASETS[dataset_id]["file_path"]
    return pd.read_csv(file_path)


def count_csv_duplicates(dataset_id: str) -> int:
    """Count repeated CSV records before numeric and missing-value inference."""
    metadata = get_dataset_metadata(dataset_id)
    if "duplicate_rows" not in metadata:
        fields = pd.read_csv(metadata["file_path"], dtype=str, na_filter=False)
        metadata["duplicate_rows"] = int(fields.duplicated().sum())
    return metadata["duplicate_rows"]


def store_dataset_metadata(dataset_id: str, metadata: Dict[str, Any]):
    """Store dataset metadata"""
    DATASETS[dataset_id] = metadata


def get_dataset_metadata(dataset_id: str) -> Dict[str, Any]:
    """Retrieve dataset metadata"""
    if dataset_id not in DATASETS:
        raise ValueError(f"Dataset {dataset_id} not found")
    return DATASETS[dataset_id]


def is_numeric_dtype(dtype) -> bool:
    """Check if a pandas dtype is numeric"""
    return pd.api.types.is_numeric_dtype(dtype)


def is_categorical_dtype(series: pd.Series) -> bool:
    """Check if a series should be treated as categorical"""
    if pd.api.types.is_object_dtype(series):
        return True
    if pd.api.types.is_categorical_dtype(series):
        return True
    # Check if numeric but has few unique values (likely categorical)
    if pd.api.types.is_numeric_dtype(series):
        unique_ratio = series.nunique() / len(series)
        return unique_ratio < 0.05 and series.nunique() < 20
    return False


def detect_problem_type(target_series: pd.Series) -> str:
    """
    Detect whether the problem is classification or regression
    based on the target variable
    """
    # If categorical or object type, it's classification
    if is_categorical_dtype(target_series):
        return "classification"
    
    # If numeric with many unique values, it's regression
    if is_numeric_dtype(target_series.dtype):
        unique_ratio = target_series.nunique() / len(target_series)
        if unique_ratio > 0.05:
            return "regression"
        else:
            return "classification"
    
    return "classification"


def safe_json_convert(obj: Any) -> Any:
    """Convert numpy/pandas types to JSON-serializable types"""
    import numpy as np
    
    if isinstance(obj, (float, np.floating)) and not np.isfinite(obj):
        return None
    if isinstance(obj, (np.integer, np.floating)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif pd.isna(obj):
        return None
    return obj
