import React, { useEffect, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import { ChartWrapper } from '@/components/ChartWrapper';

export const ModelingPage: React.FC = () => {
  const [datasetId, setDatasetId] = useState<string | null>(null);
  const [targetColumn, setTargetColumn] = useState('');
  const [columns, setColumns] = useState<string[]>([]);

  useEffect(() => {
    const id = sessionStorage.getItem('currentDatasetId');
    const cols = sessionStorage.getItem('columnNames');
    if (id) setDatasetId(id);
    if (cols) setColumns(JSON.parse(cols));
  }, []);

  const mutation = useMutation({
    mutationFn: (target: string) => 
      apiService.trainModel(datasetId!, target),
  });

  const handleTrain = () => {
    if (targetColumn && datasetId) {
      mutation.mutate(targetColumn);
    }
  };

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">ML Modeling</h1>

        <div className="card mb-8">
          <h2 className="text-xl font-semibold mb-4">Train Baseline Model</h2>
          <div className="flex gap-4">
            <select
              value={targetColumn}
              onChange={(e) => setTargetColumn(e.target.value)}
              className="input-field flex-1"
            >
              <option value="">Select target column...</option>
              {columns.map((col) => (
                <option key={col} value={col}>{col}</option>
              ))}
            </select>
            <button
              onClick={handleTrain}
              disabled={!targetColumn || mutation.isPending}
              className="btn-primary"
            >
              {mutation.isPending ? 'Training...' : 'Train Model'}
            </button>
          </div>
        </div>

        {mutation.data && (
          <>
            <div className="card mb-8">
              <h2 className="text-xl font-semibold mb-4">Model Performance</h2>
              <div className="grid md:grid-cols-3 gap-4">
                {mutation.data.metrics.accuracy && (
                  <div>
                    <p className="text-gray-600">Accuracy</p>
                    <p className="text-2xl font-bold">{(mutation.data.metrics.accuracy * 100).toFixed(2)}%</p>
                  </div>
                )}
                {mutation.data.metrics.r2_score && (
                  <div>
                    <p className="text-gray-600">R² Score</p>
                    <p className="text-2xl font-bold">{mutation.data.metrics.r2_score.toFixed(3)}</p>
                  </div>
                )}
              </div>
            </div>

            <ChartWrapper
              data={mutation.data.feature_importances.map(f => ({
                feature: f.feature,
                importance: f.importance
              }))}
              dataKey="importance"
              xKey="feature"
              title="Feature Importances"
            />
          </>
        )}
      </div>
    </div>
  );
};
