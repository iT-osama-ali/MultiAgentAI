'use client';

import { useState, useRef } from 'react';
import { useMutation } from '@tanstack/react-query';
import { Upload, File, CheckCircle, XCircle } from 'lucide-react';
import { uploadAPI } from '@/lib/api';

interface FileUploadProps {
  onUploadSuccess?: () => void;
}

export default function FileUpload({ onUploadSuccess }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const uploadMutation = useMutation({
    mutationFn: uploadAPI.uploadDocument,
    onSuccess: (data) => {
      console.log('Upload successful:', data);
      onUploadSuccess?.();
    },
  });

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = (file: File) => {
    uploadMutation.mutate(file);
  };

  const handleClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="space-y-4">
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={handleClick}
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
          dragActive
            ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
            : 'border-gray-300 dark:border-gray-600 hover:border-gray-400'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          className="hidden"
          accept=".pdf,.txt,.docx,.md"
          onChange={handleChange}
          disabled={uploadMutation.isPending}
        />

        <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
        
        <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
          {uploadMutation.isPending
            ? 'Uploading...'
            : 'Click or drag file to upload'}
        </p>
        
        <p className="text-xs text-gray-500 dark:text-gray-500">
          Supported: PDF, TXT, DOCX, MD
        </p>
      </div>

      {/* Upload Status */}
      {uploadMutation.isSuccess && (
        <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-3 flex items-start space-x-2">
          <CheckCircle className="w-5 h-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
          <div className="flex-1 text-sm">
            <p className="font-medium text-green-800 dark:text-green-200">
              Upload successful!
            </p>
            <p className="text-green-700 dark:text-green-300 text-xs mt-1">
              {uploadMutation.data?.filename} - {uploadMutation.data?.chunks_created} chunks created
            </p>
          </div>
        </div>
      )}

      {uploadMutation.isError && (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-3 flex items-start space-x-2">
          <XCircle className="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
          <div className="flex-1 text-sm">
            <p className="font-medium text-red-800 dark:text-red-200">
              Upload failed
            </p>
            <p className="text-red-700 dark:text-red-300 text-xs mt-1">
              {(uploadMutation.error as any)?.response?.data?.detail || 'Unknown error'}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
