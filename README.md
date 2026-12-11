# TableSage

CSV exploration app for Python and React. Profile missing values, inspect column distributions and train a first model from your table.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/penguins-profile.png">
  <img src="docs/workflow.gif" alt="The Palmer Penguins profile switches from bill length to flipper length and body mass. Body mass has a median of 4,050 g." width="880">
</picture>

Upload the [Palmer Penguins CSV](https://raw.githubusercontent.com/allisonhorst/palmerpenguins/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins.csv) and select `body_mass_g`. Of 344 penguins, 342 have recorded body mass. Their median is 4,050 g. The shaded interval spans the middle half of observations, from 3,550 to 4,750 g.

[Run TableSage locally](#quick-start) · [Dataset and attribution](https://allisonhorst.github.io/palmerpenguins/)

---

## Features

- **Automatic Data Profiling** - Comprehensive statistics, correlations, and distributions
- **Smart Cleaning Suggestions** - Detect missing values, outliers, dtype issues
- **Column classification** - Local rules infer meanings from column names and values
- **Automated ML Models** - Classification and regression with performance metrics
- **Chat Interface** - Ask supported questions about row counts, missing values, and statistics
- **Interactive Visualizations** - Charts and plots for deeper insights

---

## Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **Pandas** - Data manipulation and analysis
- **scikit-learn** - Machine learning models
- **Pydantic** - Data validation

### Frontend
- **React** + **TypeScript** - Type-safe UI components
- **TailwindCSS** - Modern styling
- **React Query** - State management and API integration
- **Recharts** - Data visualization

---

## Quick Start

### Prerequisites
CI uses Python 3.11, Node.js 22, and npm.

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend will be available at: `http://localhost:8000`  
API Documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
# From the repository root
cd frontend

# Install dependencies
npm ci

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

---

## Uploaded data

The backend validates each UTF-8 CSV before saving accepted uploads to `uploads/` under its working directory. The dataset index lives in memory. To remove a CSV while the server is running, call `DELETE /datasets/{dataset_id}`. After a restart, the file stays on disk and its old ID no longer resolves. Remove any unwanted files from the upload directory on the server. Schema inference and chat use local rules.

## Project Structure

```
TableSage/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI server & endpoints
│   │   ├── eda.py               # Exploratory data analysis
│   │   ├── cleaning.py          # Data cleaning suggestions
│   │   ├── modeling.py          # ML model training
│   │   ├── llm.py               # LLM integration placeholders
│   │   ├── schemas.py           # Pydantic models
│   │   └── utils.py             # Helper functions
│   ├── tests/
│   │   └── test_api.py
│   ├── uploads/                 # Uploaded CSV files
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── services/            # API integration
│   │   ├── types/               # TypeScript types
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── tailwind.config.js
├── sample_data/
│   └── sales.csv                # Sample sales dataset
└── README.md
```

---

## API Endpoints

### Upload & Profile
- `POST /upload` - Upload CSV file and get initial metadata
- `GET /profile/{dataset_id}` - Get comprehensive profiling results

### Data Quality
- `GET /cleaning_suggestions/{dataset_id}` - Get cleaning recommendations

### Schema & Insights
- `GET /schema_llm/{dataset_id}` - Rule-based column semantics

### Machine Learning
- `POST /train_model` - Train classification or regression models
- `GET /model_results/{dataset_id}` - Get model performance metrics

### Chat Interface
- `POST /chat` - Ask natural language questions about your data

---

## Usage Example

1. **Upload CSV**
   ```bash
   curl -X POST "http://localhost:8000/upload" \
     -F "file=@your_data.csv"
   ```

2. **Get Profiling Results**
   ```bash
   curl "http://localhost:8000/profile/dataset_123"
   ```

3. **Train Model**
   ```bash
   curl -X POST "http://localhost:8000/train_model" \
     -H "Content-Type: application/json" \
     -d '{"dataset_id": "dataset_123", "target_column": "price"}'
   ```

---

## Development

### Running Tests

```bash
# Backend tests
(cd backend && python -m pip install -r requirements-dev.txt && python -m pytest tests/)

# Type-check and build the frontend
(cd frontend && npm ci && npm run build)
```

---

## Roadmap

### v0.1 (Current)
- [x] CSV upload and storage
- [x] Basic profiling and statistics
- [x] Cleaning suggestions
- [x] Baseline ML models
- [x] React frontend

### v0.2 (Planned)
- [ ] LLM integration (OpenAI/Anthropic)
- [ ] Advanced visualizations
- [ ] Data transformation UI
- [ ] Model export

### v0.3 (Future)
- [ ] Multi-file analysis
- [ ] SQL database support
- [ ] Custom model training
- [ ] Collaboration features

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## License

The project license is awaiting a maintainer decision. [License discussion](https://github.com/Abelo9996/TableSage/issues/8).

---

## Support

For issues or questions, please open an issue on GitHub.

---

**Built with ❤️ for data scientists and analysts**
