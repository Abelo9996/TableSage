"""
Machine Learning modeling module
Automatic baseline model training for classification and regression
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    r2_score, mean_squared_error, mean_absolute_error
)
import warnings
warnings.filterwarnings('ignore')

from app.schemas import ModelResponse, ModelMetrics, FeatureImportance
from app.utils import detect_problem_type, safe_json_convert


def prepare_features(df: pd.DataFrame, target_column: str) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Prepare features for modeling
    - Separate features and target
    - Handle categorical variables
    - Remove columns with too many missing values
    
    Args:
        df: Input DataFrame
        target_column: Name of the target column
    
    Returns:
        Tuple of (X, y) where X is features and y is target
    """
    # Separate target
    y = df[target_column].copy()
    X = df.drop(columns=[target_column]).copy()
    
    # Remove rows where target is missing
    valid_idx = ~y.isna()
    X = X[valid_idx]
    y = y[valid_idx]
    
    # Remove columns with >50% missing values
    missing_pct = X.isna().sum() / len(X)
    cols_to_keep = missing_pct[missing_pct <= 0.5].index.tolist()
    X = X[cols_to_keep]
    
    # Handle categorical columns - simple label encoding
    categorical_cols = X.select_dtypes(include=['object', 'category']).columns
    
    for col in categorical_cols:
        # Fill missing with 'Missing' category
        X[col] = X[col].fillna('Missing')
        
        # Simple label encoding (in production, use one-hot or target encoding)
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
    
    # Fill remaining missing numeric values with median
    numeric_cols = X.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        X[col] = X[col].fillna(X[col].median())
    
    return X, y


def train_classification_model(X_train, X_test, y_train, y_test) -> Dict:
    """
    Train baseline classification models
    
    Returns:
        Dictionary with model results
    """
    results = {}
    
    # Encode target labels if string
    if y_train.dtype == 'object':
        le = LabelEncoder()
        y_train_encoded = le.fit_transform(y_train)
        y_test_encoded = le.transform(y_test)
    else:
        y_train_encoded = y_train
        y_test_encoded = y_test
        le = None
    
    # Train Random Forest
    rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    rf.fit(X_train, y_train_encoded)
    y_pred_rf = rf.predict(X_test)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test_encoded, y_pred_rf)
    conf_matrix = confusion_matrix(y_test_encoded, y_pred_rf)
    
    # Classification report
    class_report = classification_report(
        y_test_encoded, y_pred_rf, 
        output_dict=True, 
        zero_division=0
    )
    
    # Feature importances
    feature_importances = [
        FeatureImportance(feature=feat, importance=float(imp))
        for feat, imp in zip(X_train.columns, rf.feature_importances_)
    ]
    feature_importances.sort(key=lambda x: x.importance, reverse=True)
    
    results['random_forest'] = {
        'model': rf,
        'accuracy': float(accuracy),
        'confusion_matrix': conf_matrix.tolist(),
        'classification_report': class_report,
        'feature_importances': feature_importances,
        'label_encoder': le
    }
    
    # Train Logistic Regression (if not too many classes)
    if len(np.unique(y_train_encoded)) <= 10:
        try:
            lr = LogisticRegression(max_iter=1000, random_state=42)
            lr.fit(X_train, y_train_encoded)
            y_pred_lr = lr.predict(X_test)
            
            accuracy_lr = accuracy_score(y_test_encoded, y_pred_lr)
            
            results['logistic_regression'] = {
                'model': lr,
                'accuracy': float(accuracy_lr),
                'label_encoder': le
            }
        except Exception as e:
            print(f"Logistic Regression failed: {e}")
    
    return results


def train_regression_model(X_train, X_test, y_train, y_test) -> Dict:
    """
    Train baseline regression models
    
    Returns:
        Dictionary with model results
    """
    results = {}
    
    # Train Random Forest Regressor
    rf = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=10)
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)
    
    # Calculate metrics
    r2 = r2_score(y_test, y_pred_rf)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred_rf))
    mae = mean_absolute_error(y_test, y_pred_rf)
    
    # Feature importances
    feature_importances = [
        FeatureImportance(feature=feat, importance=float(imp))
        for feat, imp in zip(X_train.columns, rf.feature_importances_)
    ]
    feature_importances.sort(key=lambda x: x.importance, reverse=True)
    
    results['random_forest'] = {
        'model': rf,
        'r2_score': float(r2),
        'rmse': float(rmse),
        'mae': float(mae),
        'feature_importances': feature_importances
    }
    
    # Train Linear Regression
    try:
        lr = LinearRegression()
        lr.fit(X_train, y_train)
        y_pred_lr = lr.predict(X_test)
        
        r2_lr = r2_score(y_test, y_pred_lr)
        rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
        mae_lr = mean_absolute_error(y_test, y_pred_lr)
        
        results['linear_regression'] = {
            'model': lr,
            'r2_score': float(r2_lr),
            'rmse': float(rmse_lr),
            'mae': float(mae_lr)
        }
    except Exception as e:
        print(f"Linear Regression failed: {e}")
    
    return results


def train_model(
    dataset_id: str,
    df: pd.DataFrame,
    target_column: str,
    model_type: Optional[str] = None,
    test_size: float = 0.2
) -> ModelResponse:
    """
    Train baseline ML models on the dataset
    
    Args:
        dataset_id: Unique identifier for the dataset
        df: Pandas DataFrame
        target_column: Name of the target variable
        model_type: 'auto', 'classification', or 'regression'
        test_size: Fraction of data to use for testing
    
    Returns:
        ModelResponse with training results and metrics
    """
    # Validate target column
    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found in dataset")
    
    # Auto-detect problem type if not specified
    if model_type is None or model_type == 'auto':
        model_type = detect_problem_type(df[target_column])
    
    # Prepare features
    X, y = prepare_features(df, target_column)
    
    if len(X) < 10:
        raise ValueError("Not enough samples to train a model (need at least 10 rows)")
    
    if len(X.columns) == 0:
        raise ValueError("No valid features found after preprocessing")
    
    # Scale features for better performance
    scaler = StandardScaler()
    X_scaled = pd.DataFrame(
        scaler.fit_transform(X),
        columns=X.columns,
        index=X.index
    )
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=test_size, random_state=42
    )
    
    # Train models based on problem type
    if model_type == 'classification':
        model_results = train_classification_model(X_train, X_test, y_train, y_test)
        
        # Use Random Forest results (best model)
        best_results = model_results['random_forest']
        
        metrics = ModelMetrics(
            model_type='classification',
            accuracy=best_results['accuracy'],
            confusion_matrix=best_results['confusion_matrix'],
            classification_report=best_results['classification_report']
        )
        feature_importances = best_results['feature_importances']
        
    else:  # regression
        model_results = train_regression_model(X_train, X_test, y_train, y_test)
        
        # Use Random Forest results (best model)
        best_results = model_results['random_forest']
        
        metrics = ModelMetrics(
            model_type='regression',
            r2_score=best_results['r2_score'],
            rmse=best_results['rmse'],
            mae=best_results['mae']
        )
        feature_importances = best_results['feature_importances']
    
    # Generate model ID
    model_id = f"{dataset_id}_model_{model_type}"
    
    return ModelResponse(
        dataset_id=dataset_id,
        target_column=target_column,
        model_type=model_type,
        metrics=metrics,
        feature_importances=feature_importances[:10],  # Top 10 features
        model_id=model_id,
        message=f"Successfully trained {model_type} model on {len(X_train)} training samples"
    )


def get_model_explanation(model_type: str, metrics: ModelMetrics) -> str:
    """
    Generate natural language explanation of model performance
    
    Args:
        model_type: 'classification' or 'regression'
        metrics: ModelMetrics object
    
    Returns:
        Natural language explanation
    """
    if model_type == 'classification':
        accuracy = metrics.accuracy * 100 if metrics.accuracy else 0
        
        if accuracy >= 90:
            quality = "excellent"
        elif accuracy >= 80:
            quality = "good"
        elif accuracy >= 70:
            quality = "decent"
        else:
            quality = "poor"
        
        return (
            f"The classification model achieved {quality} performance with "
            f"{accuracy:.1f}% accuracy on the test set."
        )
    
    else:  # regression
        r2 = metrics.r2_score if metrics.r2_score else 0
        
        if r2 >= 0.9:
            quality = "excellent"
        elif r2 >= 0.7:
            quality = "good"
        elif r2 >= 0.5:
            quality = "moderate"
        else:
            quality = "poor"
        
        return (
            f"The regression model shows {quality} performance with "
            f"R² score of {r2:.3f}. RMSE: {metrics.rmse:.3f}, MAE: {metrics.mae:.3f}"
        )
