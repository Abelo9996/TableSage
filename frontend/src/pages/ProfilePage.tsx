import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Database, TrendingUp, AlertCircle } from 'lucide-react';
import { apiService } from '@/services/api';
import { SummaryCard } from '@/components/SummaryCard';
import { TableView } from '@/components/TableView';

export const ProfilePage: React.FC = () => {
  const [datasetId, setDatasetId] = useState<string | null>(null);

  useEffect(() => {
    const id = sessionStorage.getItem('currentDatasetId');
    if (id) setDatasetId(id);
  }, []);

  const { data: profile, isLoading, error } = useQuery({
    queryKey: ['profile', datasetId],
    queryFn: () => apiService.getProfile(datasetId!),
    enabled: !!datasetId,
  });

  if (!datasetId) {
    return (
      <div className="p-8">
        <div className="card text-center">
          <AlertCircle className="h-12 w-12 text-yellow-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">No Dataset Loaded</h2>
          <p className="text-gray-600">Please upload a CSV file first.</p>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="p-8">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading profile...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8">
        <div className="card bg-red-50 border-red-200">
          <h2 className="text-xl font-semibold text-red-700 mb-2">Error</h2>
          <p className="text-red-600">{(error as any).message}</p>
        </div>
      </div>
    );
  }

  if (!profile) return null;

  const columns = [
    { key: 'name', label: 'Column' },
    { key: 'dtype', label: 'Type' },
    { key: 'count', label: 'Count', render: (v: number) => v.toLocaleString() },
    { key: 'missing', label: 'Missing', render: (v: number) => v.toLocaleString() },
    {
      key: 'missing_pct',
      label: 'Missing %',
      render: (v: number) => `${v.toFixed(2)}%`,
    },
    { key: 'unique', label: 'Unique', render: (v: number) => v.toLocaleString() },
    {
      key: 'mean',
      label: 'Mean',
      render: (mean?: number | null) => mean?.toFixed(2) ?? '-',
    },
  ];

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Dataset Profile</h1>
          <p className="text-gray-600">
            {sessionStorage.getItem('currentFilename')}
          </p>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <SummaryCard
            title="Total Rows"
            value={profile.summary.total_rows.toLocaleString()}
            icon={Database}
          />
          <SummaryCard
            title="Total Columns"
            value={profile.summary.total_columns}
            icon={TrendingUp}
          />
          <SummaryCard
            title="Missing Cells"
            value={profile.summary.missing_cells.toLocaleString()}
            subtitle={`${profile.summary.missing_pct.toFixed(2)}%`}
            icon={AlertCircle}
          />
          <SummaryCard
            title="Duplicate Rows"
            value={profile.summary.duplicate_rows.toLocaleString()}
          />
        </div>

        {/* Column Statistics */}
        <div className="card mb-8">
          <h2 className="text-xl font-semibold mb-4 text-gray-900">
            Column Statistics
          </h2>
          <TableView data={profile.columns} columns={columns} />
        </div>

        {/* Correlations */}
        {profile.correlations && profile.numeric_columns.length >= 2 && (
          <div className="card">
            <h2 className="text-xl font-semibold mb-4 text-gray-900">
              Correlation Matrix
            </h2>
            <p className="text-sm text-gray-600 mb-4">
              Showing correlations for {profile.numeric_columns.length} numeric columns
            </p>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead>
                  <tr>
                    <th className="p-2 border"></th>
                    {profile.numeric_columns.slice(0, 8).map((col) => (
                      <th key={col} className="p-2 border font-medium">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {profile.numeric_columns.slice(0, 8).map((row) => (
                    <tr key={row}>
                      <td className="p-2 border font-medium">{row}</td>
                      {profile.numeric_columns.slice(0, 8).map((col) => {
                        const value = profile.correlations![row][col];
                        const magnitude = value === null ? 0 : Math.abs(value);
                        const bgColor =
                          magnitude > 0.7
                            ? 'bg-primary-100'
                            : magnitude > 0.3
                            ? 'bg-blue-50'
                            : '';
                        return (
                          <td key={col} className={`p-2 border text-center ${bgColor}`}>
                            {value?.toFixed(2) ?? 'N/A'}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
