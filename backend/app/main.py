"""
TableSage FastAPI Backend
Main application with all API endpoints
"""
from io import BytesIO

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
from typing import Optional

from app.schemas import (
    UploadResponse, ProfileResponse, CleaningResponse,
    SchemaResponse, TrainModelRequest, ModelResponse,
    ChatRequest, ChatResponse
)
from app.utils import (
    save_uploaded_file, load_dataset, store_dataset_metadata,
    get_dataset_metadata, count_csv_duplicates
)
from app.eda import generate_profile
from app.cleaning import generate_cleaning_suggestions
from app.llm import llm_infer_schema, llm_chat
from app.modeling import train_model


# Initialize FastAPI app
app = FastAPI(
    title="TableSage API",
    description="AI Data Scientist for CSV Files",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to TableSage API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """
    Upload a CSV file and get initial metadata
    
    Returns:
        UploadResponse with dataset ID and basic information
    """
    # Validate file type
    if not (file.filename or '').lower().endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported"
        )
    
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="Uploaded CSV file is empty"
            )
        
        file_path, dataset_id = save_uploaded_file(content, file.filename)

        # Store metadata
        metadata = {
            "dataset_id": dataset_id,
            "filename": file.filename,
            "file_path": file_path,
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()}
        }
        
        store_dataset_metadata(dataset_id, metadata)
        
        return UploadResponse(
            dataset_id=dataset_id,
            filename=file.filename,
            rows=len(df),
            columns=len(df.columns),
            column_names=df.columns.tolist(),
            dtypes=metadata["dtypes"],
            message="File uploaded successfully"
        )
    
    except HTTPException:
        raise
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="CSV file is empty or invalid")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV file must be UTF-8 encoded")
    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="Failed to parse CSV file")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/profile/{dataset_id}", response_model=ProfileResponse)
async def get_profile(dataset_id: str):
    """
    Get comprehensive profiling results for a dataset
    
    Args:
        dataset_id: Unique dataset identifier
    
    Returns:
        ProfileResponse with statistics, correlations, and distributions
    """
    try:
        df = load_dataset(dataset_id)
        profile = generate_profile(dataset_id, df, duplicate_rows=count_csv_duplicates(dataset_id))
        return profile
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Profiling failed: {str(e)}")


@app.get("/cleaning_suggestions/{dataset_id}", response_model=CleaningResponse)
async def get_cleaning_suggestions(dataset_id: str):
    """
    Get data cleaning suggestions for a dataset
    
    Args:
        dataset_id: Unique dataset identifier
    
    Returns:
        CleaningResponse with detected issues and recommendations
    """
    try:
        df = load_dataset(dataset_id)
        suggestions = generate_cleaning_suggestions(dataset_id, df, duplicate_rows=count_csv_duplicates(dataset_id))
        return suggestions
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleaning analysis failed: {str(e)}")


@app.get("/schema_llm/{dataset_id}", response_model=SchemaResponse)
async def get_schema_llm(dataset_id: str):
    """
    Get LLM-inferred semantic schema for dataset columns
    
    Args:
        dataset_id: Unique dataset identifier
    
    Returns:
        SchemaResponse with semantic column interpretations
    """
    try:
        df = load_dataset(dataset_id)
        schema = llm_infer_schema(dataset_id, df)
        return schema
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Schema inference failed: {str(e)}")


@app.post("/train_model", response_model=ModelResponse)
async def train_ml_model(request: TrainModelRequest):
    """
    Train a machine learning model on the dataset
    
    Args:
        request: TrainModelRequest with dataset_id, target_column, etc.
    
    Returns:
        ModelResponse with model metrics and feature importances
    """
    try:
        df = load_dataset(request.dataset_id)
        
        # Validate target column
        if request.target_column not in df.columns:
            raise HTTPException(
                status_code=400,
                detail=f"Target column '{request.target_column}' not found"
            )
        
        # Train model
        result = train_model(
            dataset_id=request.dataset_id,
            df=df,
            target_column=request.target_column,
            model_type=request.model_type,
            test_size=request.test_size
        )
        
        return result
    
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model training failed: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat_interface(request: ChatRequest):
    """
    Chat interface for asking questions about the dataset
    
    Args:
        request: ChatRequest with dataset_id and question
    
    Returns:
        ChatResponse with natural language answer and insights
    """
    try:
        df = load_dataset(request.dataset_id)
        
        response = llm_chat(
            dataset_id=request.dataset_id,
            df=df,
            question=request.question,
            conversation_history=request.conversation_history
        )
        
        return response
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@app.get("/datasets")
async def list_datasets():
    """
    List all uploaded datasets
    
    Returns:
        List of dataset metadata
    """
    from app.utils import DATASETS
    
    datasets = []
    for dataset_id, metadata in DATASETS.items():
        datasets.append({
            "dataset_id": dataset_id,
            "filename": metadata.get("filename"),
            "rows": metadata.get("rows"),
            "columns": metadata.get("columns"),
        })
    
    return {"datasets": datasets, "count": len(datasets)}


@app.delete("/datasets/{dataset_id}")
async def delete_dataset(dataset_id: str):
    """
    Delete a dataset
    
    Args:
        dataset_id: Dataset to delete
    """
    from app.utils import DATASETS
    import os
    
    try:
        metadata = get_dataset_metadata(dataset_id)
        file_path = metadata.get("file_path")
        
        # Delete file
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
        
        # Remove from memory
        del DATASETS[dataset_id]
        
        return {"message": f"Dataset {dataset_id} deleted successfully"}
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
