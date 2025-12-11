import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '@/services/api';

export const SchemaPage: React.FC = () => {
  const [datasetId, setDatasetId] = useState<string | null>(null);

  useEffect(() => {
    const id = sessionStorage.getItem('currentDatasetId');
    if (id) setDatasetId(id);
  }, []);

  const { data: schema, isLoading } = useQuery({
    queryKey: ['schema', datasetId],
    queryFn: () => apiService.getSchema(datasetId!),
    enabled: !!datasetId,
  });

  if (!datasetId || isLoading) {
    return <div className="p-8 text-center">Loading...</div>;
  }

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Schema Analysis</h1>

        <div className="card mb-8 bg-blue-50 border-blue-200">
          <p className="text-sm text-blue-700">{schema?.note}</p>
        </div>

        <div className="card mb-8">
          <h2 className="text-xl font-semibold mb-4">Dataset Description</h2>
          <p className="text-gray-700">{schema?.overall_description}</p>
        </div>

        <div className="grid gap-4">
          {schema?.columns.map((col, idx) => (
            <div key={idx} className="card">
              <h3 className="text-lg font-semibold mb-2">{col.name}</h3>
              <div className="grid md:grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-600">Type</p>
                  <p className="font-medium">{col.inferred_type}</p>
                </div>
                <div>
                  <p className="text-gray-600">Semantic Meaning</p>
                  <p className="font-medium">{col.semantic_meaning}</p>
                </div>
              </div>
              <div className="mt-3">
                <p className="text-gray-600 text-xs">Examples</p>
                <p className="text-sm">{col.example_values.join(', ')}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
