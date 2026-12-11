import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Database, TrendingUp, AlertCircle } from 'lucide-react';
import { apiService } from '@/services/api';
import { SummaryCard } from '@/components/SummaryCard';
import { TableView } from '@/components/TableView';

export const ProfilePage: React.FC = () => {
  const [datasetId, setDatasetId] = useState<string | null>(null);

  const [selectedColumn, setSelectedColumn] = useState('');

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

  const numericName = profile.numeric_columns.includes(selectedColumn)
    ? selectedColumn
    : profile.numeric_columns[0];
  const numeric = profile.columns.find(column => column.name === numericName);
  const correlationColumns = profile.numeric_columns.slice(0, 8);
  const quantiles = [
    ['Minimum', numeric?.min],
    ['25th percentile', numeric?.q25],
    ['Median', numeric?.median],
    ['75th percentile', numeric?.q75],
    ['Maximum', numeric?.max],
  ] as const;

  const { min, q25, median, q75, max } = numeric ?? {};
  const hasRange = min != null && max != null && max > min;
  const position = (value: number) => {
    if (!hasRange) return 50;
    const scale = Math.max(Math.abs(min), Math.abs(max));
    return 100 * (value / scale - min / scale) / (max / scale - min / scale);
  };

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
          <p className="text-gray-600 [overflow-wrap:anywhere]">
            {sessionStorage.getItem('currentFilename')}
          </p>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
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

        {numeric && (
          <section className="card mb-8" aria-labelledby="numeric-heading">
            <h2 id="numeric-heading" className="text-xl font-semibold mb-4 text-gray-900">
              Numeric distribution
            </h2>
            <label htmlFor="numeric-column" className="block font-medium">Column</label>
            <select
              id="numeric-column"
              value={numeric.name}
              onChange={event => setSelectedColumn(event.target.value)}
              className="mt-1 mb-3 max-w-full rounded border border-gray-400 p-2"
            >
              {profile.numeric_columns.map(name => <option key={name}>{name}</option>)}
            </select>
            <p className="text-sm text-gray-600">
              {(numeric.count - numeric.missing).toLocaleString()} observed · {numeric.missing.toLocaleString()} missing
            </p>
            {min != null && q25 != null && median != null && q75 != null && max != null && (
              <div>
                <div aria-hidden="true" className="relative mx-1 my-3 h-8">
                  {hasRange && <div className="absolute inset-x-0 top-1/2 border-t-2 border-slate-400" />}
                  <div className="absolute inset-y-1 rounded-sm border border-teal-700 bg-teal-200"
                       style={{ left: position(q25) + '%', width: (position(q75) - position(q25)) + '%' }} />
                  <div className="absolute inset-y-0 w-1 -translate-x-1/2 bg-slate-900"
                       style={{ left: position(median) + '%' }} />
                </div>
                <p className="flex flex-wrap gap-x-4 gap-y-2 text-xs text-slate-700">
                  <span className="inline-flex items-center gap-2">
                    <span aria-hidden="true" className="h-3 w-5 rounded-sm border border-teal-700 bg-teal-200" />
                    Middle 50% of observations
                  </span>
                  <span className="inline-flex items-center gap-2">
                    <span aria-hidden="true" className="h-3 w-1 bg-slate-900" />
                    Median
                  </span>
                </p>
              </div>
            )}
            {numeric.count > numeric.missing && (
              <dl className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3 lg:grid-cols-5">
                {quantiles.map(([label, value]) => (
                  <div key={label}>
                    <dt className="text-sm text-gray-600">{label}</dt>
                    <dd className="font-medium tabular-nums break-words">{value ?? 'Unavailable'}</dd>
                  </div>
                ))}
              </dl>
            )}
          </section>
        )}

        {/* Column Statistics */}
        <div className="card mb-8">
          <h2 className="text-xl font-semibold mb-4 text-gray-900">
            Column Statistics
          </h2>
          <TableView data={profile.columns} columns={columns} scrollLabel="Scrollable column statistics" stickyRowHeaders />
        </div>

        {/* Correlations */}
        {profile.correlations && profile.numeric_columns.length >= 2 && (
          <section className="card" aria-labelledby="correlation-heading">
            <h2 id="correlation-heading" className="text-xl font-semibold mb-4 text-gray-900">
              Correlation Matrix
            </h2>
            <p className="text-sm text-gray-600 mb-4">
              {correlationColumns.length < profile.numeric_columns.length
                ? `Showing the first ${correlationColumns.length} of ${profile.numeric_columns.length} numeric columns`
                : `Showing correlations for ${correlationColumns.length} numeric columns`}
            </p>
            <p id="correlation-scroll-help" className="text-sm text-gray-600 mb-2">
              Scroll sideways to see more columns. When the table is focused, use Left and Right Arrow.
            </p>
            <div className="overflow-x-auto rounded-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary-600"
                 role="region" aria-label="Scrollable correlation table"
                 aria-describedby="correlation-scroll-help" tabIndex={0}>
              <table className="min-w-full text-sm" aria-labelledby="correlation-heading">
                <thead>
                  <tr>
                    <th scope="col" className="sticky left-0 p-2 border bg-white">Column</th>
                    {correlationColumns.map((col) => (
                      <th key={col} scope="col" className="min-w-24 max-w-32 p-2 border font-medium [overflow-wrap:anywhere]">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {correlationColumns.map((row) => (
                    <tr key={row}>
                      <th scope="row" className="sticky left-0 max-w-32 p-2 border bg-white font-medium text-left [overflow-wrap:anywhere]">{row}</th>
                      {correlationColumns.map((col) => {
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
          </section>
        )}
      </div>
    </div>
  );
};
