import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

interface ChartWrapperProps {
  data: any[];
  dataKey: string;
  xKey: string;
  title?: string;
  height?: number;
}

export const ChartWrapper: React.FC<ChartWrapperProps> = ({
  data,
  dataKey,
  xKey,
  title,
  height = 300,
}) => {
  return (
    <div className="card">
      {title && (
        <h3 className="text-lg font-semibold mb-4 text-gray-900">{title}</h3>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey={xKey} />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey={dataKey} fill="#0ea5e9" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};
