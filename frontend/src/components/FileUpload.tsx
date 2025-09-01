"use client";

import { useState, useRef } from "react";
import { useUploadFiles, useProcessFiles } from "@/hooks/useFiles";
import { Upload, Play, FileText } from "lucide-react";

export function FileUpload() {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [priority, setPriority] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const uploadMutation = useUploadFiles();
  const processMutation = useProcessFiles();

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const files = Array.from(e.dataTransfer.files);
    const validFiles = files.filter(
      (file) =>
        file.name.toLowerCase().endsWith(".txt") ||
        file.name.toLowerCase().endsWith(".pdf")
    );

    setSelectedFiles(validFiles);
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    setSelectedFiles(files);
  };

  const handleUpload = async () => {
    if (selectedFiles.length === 0) return;

    try {
      await uploadMutation.mutateAsync({ files: selectedFiles, priority });
      setSelectedFiles([]);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      console.error("Upload failed:", error);
    }
  };

  const handleProcessAll = async () => {
    try {
      await processMutation.mutateAsync({});
    } catch (error) {
      console.error("Process all failed:", error);
    }
  };

  return (
    <div className='card p-6'>
      <div className='flex justify-between items-center mb-4'>
        <h2 className='text-lg font-semibold text-gray-900'>Upload Files</h2>
        <button
          onClick={handleProcessAll}
          disabled={processMutation.isLoading}
          className='btn btn-secondary flex items-center space-x-2'
        >
          <Play className='w-4 h-4' />
          <span>Process All Pending</span>
        </button>
      </div>

      {/* Drag and Drop Area */}
      <div
        className={`relative border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          dragActive
            ? "border-primary-400 bg-primary-50"
            : "border-gray-300 hover:border-gray-400"
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          ref={fileInputRef}
          type='file'
          multiple
          accept='.txt,.pdf'
          onChange={handleFileSelect}
          className='absolute inset-0 w-full h-full opacity-0 cursor-pointer'
        />

        <Upload className='mx-auto h-12 w-12 text-gray-400' />
        <p className='mt-2 text-sm text-gray-600'>
          <span className='font-medium'>Click to upload</span> or drag and drop
        </p>
        <p className='text-xs text-gray-500'>TXT and PDF files only</p>
      </div>

      {/* Selected Files */}
      {selectedFiles.length > 0 && (
        <div className='mt-4'>
          <h3 className='text-sm font-medium text-gray-900 mb-2'>
            Selected Files ({selectedFiles.length})
          </h3>
          <div className='space-y-2 max-h-32 overflow-y-auto'>
            {selectedFiles.map((file, index) => (
              <div key={index} className='flex items-center space-x-2 text-sm'>
                <FileText className='w-4 h-4 text-gray-400' />
                <span className='text-gray-600'>{file.name}</span>
                <span className='text-gray-400'>
                  ({(file.size / 1024).toFixed(1)} KB)
                </span>
              </div>
            ))}
          </div>

          {/* Priority and Upload Controls */}
          <div className='flex items-center justify-between mt-4'>
            <div className='flex items-center space-x-2'>
              <label className='text-sm font-medium text-gray-700'>
                Priority:
              </label>
              <select
                value={priority}
                onChange={(e) => setPriority(Number(e.target.value))}
                className='input w-20'
              >
                <option value={0}>0</option>
                <option value={1}>1</option>
                <option value={2}>2</option>
                <option value={3}>3</option>
                <option value={5}>5</option>
                <option value={10}>10</option>
              </select>
            </div>

            <div className='flex space-x-2'>
              <button
                onClick={() => setSelectedFiles([])}
                className='btn btn-secondary'
              >
                Clear
              </button>
              <button
                onClick={handleUpload}
                disabled={uploadMutation.isLoading}
                className='btn btn-primary'
              >
                {uploadMutation.isLoading ? "Uploading..." : "Upload Files"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
