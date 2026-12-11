import React from 'react';

interface Column {
  key: string;
  label: string;
  render?: (value: any, row: any) => React.ReactNode;
}

interface TableViewProps {
  data: any[];
  columns: Column[];
  className?: string;
  scrollLabel?: string;
  stickyRowHeaders?: boolean;
}

export const TableView: React.FC<TableViewProps> = ({
  data,
  columns,
  className = '',
  scrollLabel,
  stickyRowHeaders = false,
}) => {
  if (data.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        No data to display
      </div>
    );
  }

  return (
    <div
      className={`overflow-x-auto focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary-600 ${className}`}
      role={scrollLabel ? 'region' : undefined}
      aria-label={scrollLabel}
      tabIndex={scrollLabel ? 0 : undefined}
    >
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            {columns.map((column, index) => (
              <th
                key={column.key}
                scope="col"
                className={`px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider ${stickyRowHeaders && index === 0 ? 'sticky left-0 bg-gray-50' : ''}`}
              >
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {data.map((row, rowIndex) => (
            <tr key={rowIndex} className="hover:bg-gray-50">
              {columns.map((column, index) => {
                const rowHeader = stickyRowHeaders && index === 0;
                const Cell = rowHeader ? 'th' : 'td';
                return (
                  <Cell
                    key={`${rowIndex}-${column.key}`}
                    scope={rowHeader ? 'row' : undefined}
                    className={`px-6 py-4 text-sm text-gray-900 ${rowHeader
                      ? 'sticky left-0 bg-white text-left font-medium min-w-24 max-w-40 [overflow-wrap:anywhere]'
                      : 'whitespace-nowrap'}`}
                  >
                    {column.render
                      ? column.render(row[column.key], row)
                      : row[column.key]}
                  </Cell>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
