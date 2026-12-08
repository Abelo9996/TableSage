# TableSage Backend

FastAPI backend for TableSage - AI Data Scientist for CSV files.

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Server

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API will be available at: http://localhost:8000
API Documentation: http://localhost:8000/docs

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application and endpoints
│   ├── schemas.py       # Pydantic models for validation
│   ├── utils.py         # Helper functions
│   ├── eda.py           # Data profiling and statistics
│   ├── cleaning.py      # Data quality checks
│   ├── modeling.py      # ML model training
│   └── llm.py           # LLM integration (placeholder)
├── tests/
│   └── test_api.py      # API tests
├── uploads/             # Uploaded CSV files
└── requirements.txt
```

Uploaded files remain on disk after a restart. See [uploaded data and deletion](../README.md#uploaded-data).

## API Endpoints

- `POST /upload` - Upload CSV file
- `GET /profile/{dataset_id}` - Get profiling results
- `GET /cleaning_suggestions/{dataset_id}` - Get cleaning suggestions
- `GET /schema_llm/{dataset_id}` - Get locally inferred column semantics
- `POST /train_model` - Train ML model
- `POST /chat` - Chat interface
- `GET /datasets` - List all datasets
- `DELETE /datasets/{dataset_id}` - Delete dataset

## Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests/ -v
```
