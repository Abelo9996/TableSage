import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { AlertCircle, CheckCircle, Info } from 'lucide-react';
import { apiService } from '@/services/api';
import { SEVERITY_COLORS } from '@/config';

export const CleaningPage: React.FC = () => {
  const [datasetId, setDatasetId] = useState<string | null>(null);

  useEffect(() => {
    const id = sessionStorage.getItem('currentDatasetId');
    if (id) setDatasetId(id);
  }, []);

  const { data: cleaning, isLoading } = useQuery({
    queryKey: ['cleaning', datasetId],
    queryFn: () => apiService.getCleaningSuggestions(datasetId!),
    enabled: !!datasetId,
  });

  if (!datasetId) {
    return <div className="p-8 text-center">No dataset loaded</div>;
  }

  if (isLoading) {
    return <div className="p-8 text-center">Loading...</div>;
  }

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Data Cleaning Suggestions</h1>

        <div className="card mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-semibold">Quality Score</h2>
              <p className="text-gray-600">Overall data quality rating</p>
            </div>
            <div className="text-5xl font-bold text-primary-600">
              {cleaning?.quality_score.toFixed(0)}
              <span className="text-2xl text-gray-500">/100</span>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          {cleaning?.issues.map((issue, idx) => (
            <div key={idx} className={`card border-l-4 ${
              issue.severity === 'high' ? 'border-red-500' :
              issue.severity === 'medium' ? 'border-yellow-500' :
              'border-blue-500'
            }`}>
              <div className="flex items-start gap-4">
                {issue.severity === 'high' ? <AlertCircle className="h-6 w-6 text-red-500" /> :
                 issue.severity === 'medium' ? <Info className="h-6 w-6 text-yellow-500" /> :
                 <CheckCircle className="h-6 w-6 text-blue-500" />}
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <h3 className="font-semibold">{issue.column}</h3>
                    <span className={`text-xs px-2 py-1 rounded ${SEVERITY_COLORS[issue.severity]}`}>
                      {issue.severity}
                    </span>
                  </div>
                  <p className="text-gray-700 mb-2">{issue.description}</p>
                  <p className="text-sm text-gray-600 bg-gray-50 p-2 rounded">
                    💡 {issue.suggestion}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
