"""
Pydantic schemas for request/response validation
"""
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    """Response model for file upload"""
    dataset_id: str
    filename: str
    rows: int
    columns: int
    column_names: List[str]
    dtypes: Dict[str, str]
    message: str


class ColumnStats(BaseModel):
    """Statistics for a single column"""
    name: str
    dtype: str
    count: int
    missing: int
    missing_pct: float
    unique: int
    unique_pct: float
    
    # Numeric stats
    mean: Optional[float] = None
    std: Optional[float] = None
    min: Optional[float] = None
    q25: Optional[float] = None
    median: Optional[float] = None
    q75: Optional[float] = None
    max: Optional[float] = None
    
    # Categorical stats
    top_values: Optional[Dict[str, int]] = None
    mode: Optional[str] = None


class ProfileResponse(BaseModel):
    """Comprehensive profiling results"""
    dataset_id: str
    summary: Dict[str, Any]
    columns: List[ColumnStats]
    correlations: Optional[Dict[str, Dict[str, Optional[float]]]] = None
    numeric_columns: List[str]
    categorical_columns: List[str]


class CleaningIssue(BaseModel):
    """A single data quality issue"""
    column: str
    issue_type: str
    severity: str  # 'high', 'medium', 'low'
    description: str
    affected_rows: int
    suggestion: str


class CleaningResponse(BaseModel):
    """Data cleaning suggestions"""
    dataset_id: str
    issues: List[CleaningIssue]
    total_issues: int
    quality_score: float  # 0-100


class SchemaColumn(BaseModel):
    """LLM-inferred schema information"""
    name: str
    inferred_type: str
    semantic_meaning: str
    example_values: List[str]


class SchemaResponse(BaseModel):
    """LLM schema inference results"""
    dataset_id: str
    columns: List[SchemaColumn]
    overall_description: str
    note: str = "LLM integration placeholder - replace with actual LLM"


class TrainModelRequest(BaseModel):
    """Request to train a model"""
    dataset_id: str
    target_column: str
    model_type: Optional[str] = None  # 'auto', 'classification', 'regression'
    test_size: float = Field(default=0.2, ge=0.1, le=0.5)


class ModelMetrics(BaseModel):
    """Model performance metrics"""
    model_type: str
    accuracy: Optional[float] = None
    r2_score: Optional[float] = None
    rmse: Optional[float] = None
    mae: Optional[float] = None
    confusion_matrix: Optional[List[List[int]]] = None
    classification_report: Optional[Dict[str, Any]] = None


class FeatureImportance(BaseModel):
    """Feature importance for a model"""
    feature: str
    importance: float


class ModelResponse(BaseModel):
    """Model training results"""
    dataset_id: str
    target_column: str
    model_type: str
    metrics: ModelMetrics
    feature_importances: List[FeatureImportance]
    model_id: str
    message: str


class ChatRequest(BaseModel):
    """Chat interface request"""
    dataset_id: str
    question: str
    conversation_history: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    """Chat interface response"""
    dataset_id: str
    question: str
    answer: str
    insights: Optional[Dict[str, Any]] = None
    note: str = "LLM integration placeholder - replace with actual LLM"
