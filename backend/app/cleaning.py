"""
Data cleaning suggestions module
Detects data quality issues and provides recommendations
"""
import pandas as pd
import numpy as np
from typing import List, Optional
from app.schemas import CleaningIssue, CleaningResponse
from app.utils import is_numeric_dtype, is_categorical_dtype


def detect_missing_values(df: pd.DataFrame) -> List[CleaningIssue]:
    """
    Detect missing value patterns and suggest fixes
    """
    issues = []
    
    for col in df.columns:
        missing_count = df[col].isna().sum()
        if missing_count > 0:
            missing_pct = missing_count / len(df) * 100
            
            # Determine severity
            if missing_pct > 50:
                severity = "high"
                suggestion = f"Consider dropping column '{col}' - over 50% missing"
            elif missing_pct > 20:
                severity = "medium"
                if is_numeric_dtype(df[col].dtype):
                    suggestion = f"Impute with median or mean, or use advanced imputation"
                else:
                    suggestion = f"Impute with mode or 'Unknown' category"
            else:
                severity = "low"
                suggestion = f"Consider removing rows or simple imputation"
            
            issues.append(CleaningIssue(
                column=col,
                issue_type="missing_values",
                severity=severity,
                description=f"{missing_count} missing values ({missing_pct:.1f}%)",
                affected_rows=int(missing_count),
                suggestion=suggestion
            ))
    
    return issues


def detect_outliers(df: pd.DataFrame) -> List[CleaningIssue]:
    """
    Detect outliers using IQR method
    """
    issues = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 4:
            continue
        
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = ((series < lower_bound) | (series > upper_bound)).sum()
        
        if outliers > 0:
            outlier_pct = outliers / len(series) * 100
            
            if outlier_pct > 10:
                severity = "high"
            elif outlier_pct > 5:
                severity = "medium"
            else:
                severity = "low"
            
            issues.append(CleaningIssue(
                column=col,
                issue_type="outliers",
                severity=severity,
                description=f"{outliers} outliers detected ({outlier_pct:.1f}%) using IQR method",
                affected_rows=int(outliers),
                suggestion=f"Review outliers: values < {lower_bound:.2f} or > {upper_bound:.2f}. "
                          f"Consider capping, transformation, or removal if erroneous."
            ))
    
    return issues


def detect_categorical_imbalance(df: pd.DataFrame) -> List[CleaningIssue]:
    """
    Detect imbalanced categorical variables
    """
    issues = []
    
    for col in df.columns:
        if is_categorical_dtype(df[col]) and df[col].nunique() > 1:
            value_counts = df[col].value_counts()
            total = len(df[col].dropna())
            
            if total == 0:
                continue
            
            # Check if any category dominates
            max_freq = value_counts.iloc[0]
            max_pct = max_freq / total * 100
            
            if max_pct > 90:
                severity = "high"
                issues.append(CleaningIssue(
                    column=col,
                    issue_type="categorical_imbalance",
                    severity=severity,
                    description=f"Heavily imbalanced: '{value_counts.index[0]}' appears {max_pct:.1f}% of the time",
                    affected_rows=int(max_freq),
                    suggestion=f"Column has very low variance. Consider dropping or combining rare categories."
                ))
            elif max_pct > 70:
                severity = "medium"
                issues.append(CleaningIssue(
                    column=col,
                    issue_type="categorical_imbalance",
                    severity=severity,
                    description=f"Moderately imbalanced: '{value_counts.index[0]}' appears {max_pct:.1f}% of the time",
                    affected_rows=int(max_freq),
                    suggestion=f"May need stratified sampling or SMOTE for modeling."
                ))
    
    return issues


def detect_dtype_issues(df: pd.DataFrame) -> List[CleaningIssue]:
    """
    Detect potential data type mismatches
    """
    issues = []
    
    for col in df.columns:
        series = df[col]
        
        # Check if object type could be numeric
        if series.dtype == 'object':
            # Try converting to numeric
            numeric_series = pd.to_numeric(series, errors='coerce')
            convertible = (~numeric_series.isna()).sum()
            total_non_null = (~series.isna()).sum()
            
            if total_non_null > 0 and convertible / total_non_null > 0.9:
                issues.append(CleaningIssue(
                    column=col,
                    issue_type="dtype_mismatch",
                    severity="medium",
                    description=f"Column is 'object' type but {convertible}/{total_non_null} values are numeric",
                    affected_rows=int(total_non_null - convertible),
                    suggestion=f"Convert to numeric type: pd.to_numeric(df['{col}'], errors='coerce')"
                ))
        
        # Check for high cardinality in categorical columns
        if series.dtype == 'object':
            unique_count = series.nunique()
            total = len(series.dropna())
            
            if total > 0 and unique_count / total > 0.95:
                issues.append(CleaningIssue(
                    column=col,
                    issue_type="high_cardinality",
                    severity="low",
                    description=f"Very high cardinality: {unique_count} unique values out of {total}",
                    affected_rows=0,
                    suggestion=f"This column may be an identifier. Consider dropping for modeling or using hash encoding."
                ))
    
    return issues


def detect_duplicates(df: pd.DataFrame, duplicate_rows: Optional[int] = None) -> List[CleaningIssue]:
    """
    Detect duplicate rows
    """
    issues = []
    duplicates = df.duplicated().sum() if duplicate_rows is None else duplicate_rows
    
    if duplicates > 0:
        dup_pct = duplicates / len(df) * 100
        
        if dup_pct > 10:
            severity = "high"
        elif dup_pct > 5:
            severity = "medium"
        else:
            severity = "low"
        
        issues.append(CleaningIssue(
            column="__all__",
            issue_type="duplicate_rows",
            severity=severity,
            description=f"{duplicates} duplicate rows found ({dup_pct:.1f}%)",
            affected_rows=int(duplicates),
            suggestion="Review rows with identical field values in the original CSV before removing repeated records."
        ))
    
    return issues


def calculate_quality_score(issues: List[CleaningIssue], total_rows: int, total_cols: int) -> float:
    """
    Calculate overall data quality score (0-100)
    Higher is better
    """
    if not issues:
        return 100.0
    
    # Penalty points based on severity
    penalty = 0
    for issue in issues:
        if issue.severity == "high":
            penalty += 15
        elif issue.severity == "medium":
            penalty += 8
        elif issue.severity == "low":
            penalty += 3
    
    # Normalize penalty
    max_penalty = 100
    penalty = min(penalty, max_penalty)
    
    return max(0.0, 100.0 - penalty)


def generate_cleaning_suggestions(dataset_id: str, df: pd.DataFrame, *, duplicate_rows: Optional[int] = None) -> CleaningResponse:
    """
    Generate comprehensive data cleaning suggestions
    
    Args:
        dataset_id: Unique identifier for the dataset
        df: Pandas DataFrame to analyze
    
    Returns:
        CleaningResponse with all detected issues and suggestions
    """
    all_issues = []
    
    # Run all detection functions
    all_issues.extend(detect_missing_values(df))
    all_issues.extend(detect_outliers(df))
    all_issues.extend(detect_categorical_imbalance(df))
    all_issues.extend(detect_dtype_issues(df))
    all_issues.extend(detect_duplicates(df, duplicate_rows))
    
    # Sort by severity (high -> medium -> low)
    severity_order = {"high": 0, "medium": 1, "low": 2}
    all_issues.sort(key=lambda x: severity_order[x.severity])
    
    # Calculate quality score
    quality_score = calculate_quality_score(all_issues, len(df), len(df.columns))
    
    return CleaningResponse(
        dataset_id=dataset_id,
        issues=all_issues,
        total_issues=len(all_issues),
        quality_score=quality_score
    )
