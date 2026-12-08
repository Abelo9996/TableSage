// API Response Types

export interface UploadResponse {
  dataset_id: string;
  filename: string;
  rows: number;
  columns: number;
  column_names: string[];
  dtypes: Record<string, string>;
  message: string;
}

export interface ColumnStats {
  name: string;
  dtype: string;
  count: number;
  missing: number;
  missing_pct: number;
  unique: number;
  unique_pct: number;
  mean?: number | null;
  std?: number;
  min?: number;
  q25?: number;
  median?: number;
  q75?: number;
  max?: number;
  top_values?: Record<string, number>;
  mode?: string;
}

export interface ProfileResponse {
  dataset_id: string;
  summary: {
    total_rows: number;
    total_columns: number;
    total_cells: number;
    missing_cells: number;
    missing_pct: number;
    duplicate_rows: number;
    memory_size_bytes: number;
  };
  columns: ColumnStats[];
  correlations?: Record<string, Record<string, number | null>> | null;
  numeric_columns: string[];
  categorical_columns: string[];
}

export interface CleaningIssue {
  column: string;
  issue_type: string;
  severity: 'high' | 'medium' | 'low';
  description: string;
  affected_rows: number;
  suggestion: string;
}

export interface CleaningResponse {
  dataset_id: string;
  issues: CleaningIssue[];
  total_issues: number;
  quality_score: number;
}

export interface SchemaColumn {
  name: string;
  inferred_type: string;
  semantic_meaning: string;
  example_values: string[];
}

export interface SchemaResponse {
  dataset_id: string;
  columns: SchemaColumn[];
  overall_description: string;
  note: string;
}

export interface ModelMetrics {
  model_type: string;
  accuracy?: number;
  r2_score?: number;
  rmse?: number;
  mae?: number;
  confusion_matrix?: number[][];
  classification_report?: Record<string, any>;
}

export interface FeatureImportance {
  feature: string;
  importance: number;
}

export interface ModelResponse {
  dataset_id: string;
  target_column: string;
  model_type: string;
  metrics: ModelMetrics;
  feature_importances: FeatureImportance[];
  model_id: string;
  message: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatResponse {
  dataset_id: string;
  question: string;
  answer: string;
  insights?: Record<string, any>;
  note: string;
}

export interface Dataset {
  dataset_id: string;
  filename: string;
  rows: number;
  columns: number;
}
