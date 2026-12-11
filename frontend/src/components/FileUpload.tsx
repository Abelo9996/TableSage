import React, { useCallback, useRef, useState } from 'react';
import { Upload } from 'lucide-react';
import { apiService } from '@/services/api';
import type { UploadResponse } from '@/types/api';

interface FileUploadProps {
  onUploadSuccess: (data: UploadResponse) => void;
}

export const FileUpload: React.FC<FileUploadProps> = ({ onUploadSuccess }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const uploadInProgress = useRef(false);

  const handleFile = useCallback(async (file: File) => {
    if (uploadInProgress.current) return;
    if (!file.name.toLowerCase().endsWith('.csv')) {
      setError('Please upload a CSV file');
      return;
    }

    uploadInProgress.current = true;
    setUploading(true);
    setError(null);

    try {
      const result = await apiService.uploadCSV(file);
      onUploadSuccess(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed. Please try again.');
    } finally {
      uploadInProgress.current = false;
      setUploading(false);
    }
  }, [onUploadSuccess]);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const files = e.dataTransfer.files;
    if (files && files[0]) {
      void handleFile(files[0]);
    }
  }, [handleFile]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.currentTarget.files?.[0];
    e.currentTarget.value = '';
    if (file) void handleFile(file);
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div
        className={`relative border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
          dragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-primary-400'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          accept=".csv"
          onChange={handleChange}
          className="peer sr-only"
          id="file-upload"
          disabled={uploading}
        />
        <label
          htmlFor="file-upload"
          className="cursor-pointer flex flex-col items-center rounded-md peer-focus-visible:outline peer-focus-visible:outline-2 peer-focus-visible:outline-offset-8 peer-focus-visible:outline-primary-600"
        >
          {uploading ? (
            <>
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
              <p className="text-gray-600">Uploading...</p>
            </>
          ) : (
            <>
              <Upload className="h-12 w-12 text-primary-600 mb-4" />
              <p className="text-lg font-medium text-gray-700 mb-2">
                Drop your CSV file here or click to browse
              </p>
              <p className="text-sm text-gray-500">
                Support for .csv files up to 100MB
              </p>
            </>
          )}
        </label>
      </div>

      {error && (
        <div role="alert" className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-red-700">{error}</p>
        </div>
      )}
    </div>
  );
};
