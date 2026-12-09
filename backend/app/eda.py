"""
Exploratory Data Analysis (EDA) module
Implements profiling logic similar to pandas-profiling
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from app.schemas import ColumnStats, ProfileResponse
from app.utils import is_numeric_dtype, is_categorical_dtype, safe_json_convert


def compute_column_stats(df: pd.DataFrame, col_name: str) -> ColumnStats:
    """
    Compute comprehensive statistics for a single column
    """
    series = df[col_name]
    total_count = len(series)
    missing_count = series.isna().sum()
    unique_count = series.nunique()
    
    stats = {
        "name": col_name,
        "dtype": str(series.dtype),
        "count": total_count,
        "missing": int(missing_count),
        "missing_pct": float(missing_count / total_count * 100) if total_count > 0 else 0.0,
        "unique": int(unique_count),
        "unique_pct": float(unique_count / total_count * 100) if total_count > 0 else 0.0,
    }
    
    # Numeric statistics
    if is_numeric_dtype(series.dtype):
        stats.update({
            "mean": safe_json_convert(series.mean()),
            "std": safe_json_convert(series.std()),
            "min": safe_json_convert(series.min()),
            "q25": safe_json_convert(series.quantile(0.25)),
            "median": safe_json_convert(series.median()),
            "q75": safe_json_convert(series.quantile(0.75)),
            "max": safe_json_convert(series.max()),
        })
    
    # Categorical statistics
    if is_categorical_dtype(series):
        value_counts = series.value_counts().head(10)
        stats["top_values"] = {
            str(k): int(v) for k, v in value_counts.items()
        }
        if len(value_counts) > 0:
            stats["mode"] = str(value_counts.index[0])
    
    return ColumnStats(**stats)


def compute_correlations(df: pd.DataFrame) -> Optional[Dict[str, Dict[str, Optional[float]]]]:
    """
    Compute correlation matrix for numeric columns
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_cols) < 2:
        return None
    
    corr_matrix = df[numeric_cols].corr()
    
    # Convert to nested dict format
    correlations = {}
    for col1 in numeric_cols:
        correlations[col1] = {}
        for col2 in numeric_cols:
            correlations[col1][col2] = safe_json_convert(corr_matrix.loc[col1, col2])
    
    return correlations


def generate_profile(dataset_id: str, df: pd.DataFrame, *, duplicate_rows: Optional[int] = None) -> ProfileResponse:
    """
    Generate comprehensive profiling report for the dataset
    
    Args:
        dataset_id: Unique identifier for the dataset
        df: Pandas DataFrame to profile
    
    Returns:
        ProfileResponse containing all profiling information
    """
    # Overall summary statistics
    summary = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "total_cells": len(df) * len(df.columns),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()) if duplicate_rows is None else duplicate_rows,
        "memory_size_bytes": int(df.memory_usage(deep=True).sum()),
    }
    
    # Calculate missing percentage
    if summary["total_cells"] > 0:
        summary["missing_pct"] = float(
            summary["missing_cells"] / summary["total_cells"] * 100
        )
    else:
        summary["missing_pct"] = 0.0
    
    # Compute stats for each column
    column_stats = []
    for col in df.columns:
        try:
            stats = compute_column_stats(df, col)
            column_stats.append(stats)
        except Exception as e:
            # Handle edge cases gracefully
            print(f"Error computing stats for column {col}: {e}")
            continue
    
    # Separate numeric and categorical columns
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_columns = [
        col for col in df.columns 
        if is_categorical_dtype(df[col])
    ]
    
    # Compute correlations
    correlations = compute_correlations(df)
    
    return ProfileResponse(
        dataset_id=dataset_id,
        summary=summary,
        columns=column_stats,
        correlations=correlations,
        numeric_columns=numeric_columns,
        categorical_columns=categorical_columns,
    )


def get_distribution_data(df: pd.DataFrame, column: str, bins: int = 20) -> Dict[str, Any]:
    """
    Get distribution data for plotting
    
    Args:
        df: DataFrame
        column: Column name
        bins: Number of bins for numeric data
    
    Returns:
        Distribution data for frontend visualization
    """
    series = df[column]
    
    if is_numeric_dtype(series.dtype):
        # Histogram data for numeric columns
        counts, bin_edges = np.histogram(series.dropna(), bins=bins)
        return {
            "type": "histogram",
            "bins": bin_edges.tolist(),
            "counts": counts.tolist(),
        }
    else:
        # Bar chart data for categorical columns
        value_counts = series.value_counts().head(20)
        return {
            "type": "bar",
            "labels": [str(k) for k in value_counts.index],
            "counts": value_counts.values.tolist(),
        }


def get_top_correlations(df: pd.DataFrame, threshold: float = 0.5) -> List[Dict[str, Any]]:
    """
    Find strong correlations between numeric variables
    
    Args:
        df: DataFrame
        threshold: Minimum absolute correlation value
    
    Returns:
        List of strong correlations
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_cols) < 2:
        return []
    
    corr_matrix = df[numeric_cols].corr()
    strong_corrs = []
    
    for i, col1 in enumerate(numeric_cols):
        for col2 in numeric_cols[i+1:]:
            corr_value = corr_matrix.loc[col1, col2]
            if abs(corr_value) >= threshold:
                strong_corrs.append({
                    "column1": col1,
                    "column2": col2,
                    "correlation": float(corr_value),
                    "strength": "strong" if abs(corr_value) >= 0.7 else "moderate"
                })
    
    # Sort by absolute correlation value
    strong_corrs.sort(key=lambda x: abs(x["correlation"]), reverse=True)
    
    return strong_corrs
