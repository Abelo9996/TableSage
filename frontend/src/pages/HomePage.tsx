import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FileUpload } from '@/components/FileUpload';
import type { UploadResponse } from '@/types/api';
import { ROUTES } from '@/config';

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const [uploadedData, setUploadedData] = useState<UploadResponse | null>(null);

  const handleUploadSuccess = (data: UploadResponse) => {
    setUploadedData(data);
    // Store dataset ID in sessionStorage
    sessionStorage.setItem('currentDatasetId', data.dataset_id);
    sessionStorage.setItem('currentFilename', data.filename);
    sessionStorage.setItem('columnNames', JSON.stringify(data.column_names));
    
    // Navigate to profile page
    setTimeout(() => {
      navigate(ROUTES.PROFILE);
    }, 1000);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            🧙‍♂️ TableSage
          </h1>
          <p className="text-xl text-gray-600 mb-2">
            AI Data Scientist for CSV Files
          </p>
          <p className="text-gray-500">
            Upload your CSV and get instant insights, cleaning suggestions, and
            automated ML models
          </p>
        </div>

        <FileUpload onUploadSuccess={handleUploadSuccess} />

        {uploadedData && (
          <div className="mt-8 card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Upload Successful!
            </h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Filename</p>
                <p className="font-medium">{uploadedData.filename}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Rows</p>
                <p className="font-medium">{uploadedData.rows.toLocaleString()}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Columns</p>
                <p className="font-medium">{uploadedData.columns}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Dataset ID</p>
                <p className="font-medium text-xs">{uploadedData.dataset_id}</p>
              </div>
            </div>
            <p className="text-sm text-primary-600 mt-4">
              Redirecting to profile page...
            </p>
          </div>
        )}

        <div className="mt-16 grid md:grid-cols-3 gap-6">
          <div className="text-center p-6">
            <div className="text-4xl mb-3">📊</div>
            <h3 className="font-semibold text-gray-900 mb-2">Auto Profiling</h3>
            <p className="text-sm text-gray-600">
              Get comprehensive statistics and correlations automatically
            </p>
          </div>
          <div className="text-center p-6">
            <div className="text-4xl mb-3">🧹</div>
            <h3 className="font-semibold text-gray-900 mb-2">Smart Cleaning</h3>
            <p className="text-sm text-gray-600">
              Detect quality issues and get actionable recommendations
            </p>
          </div>
          <div className="text-center p-6">
            <div className="text-4xl mb-3">🤖</div>
            <h3 className="font-semibold text-gray-900 mb-2">Auto ML</h3>
            <p className="text-sm text-gray-600">
              Train baseline models with feature importances
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
