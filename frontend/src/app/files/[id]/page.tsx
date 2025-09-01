"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  RefreshCw,
  FileText,
  Calendar,
  Hash,
  Folder,
  Tag,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle,
} from "lucide-react";

interface FileDetail {
  FileID: number;
  OriginalName: string;
  CurrentName: string;
  InputPath: string;
  OutputPath?: string;
  ContentHash: string;
  Status: string;
  Priority: number;
  FileType: string;
  FileSize: number;
  TimestampAdded: string;
  TimestampProcessed?: string;
}

interface AISuggestion {
  SuggestionID: number;
  SuggestedName: string;
  SuggestedPath: string;
  Tags: string;
  Summary: string;
  RawResponse: string;
  IsApplied: boolean;
  CreatedAt: string;
}

interface Version {
  VersionID: number;
  PreviousName: string;
  PreviousPath: string;
  NewName: string;
  NewPath: string;
  ChangeType: string;
  CreatedAt: string;
}

export default function FileDetailPage() {
  const params = useParams();
  const router = useRouter();
  const fileId = params.id as string;

  const [file, setFile] = useState<FileDetail | null>(null);
  const [suggestions, setSuggestions] = useState<AISuggestion[]>([]);
  const [versions, setVersions] = useState<Version[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reprocessing, setReprocessing] = useState(false);

  useEffect(() => {
    if (fileId) {
      loadFileDetails();
    }
  }, [fileId]);

  const loadFileDetails = async () => {
    try {
      setLoading(true);

      // Load file details
      const fileResponse = await fetch(`http://localhost:8000/files/${fileId}`);
      if (!fileResponse.ok) throw new Error("Failed to load file details");
      const fileData = await fileResponse.json();
      setFile(fileData);

      // Load AI suggestions
      const suggestionsResponse = await fetch(
        `http://localhost:8000/files/${fileId}/suggestions`
      );
      if (suggestionsResponse.ok) {
        const suggestionsData = await suggestionsResponse.json();
        setSuggestions(suggestionsData);
      }

      // Load version history
      const versionsResponse = await fetch(
        `http://localhost:8000/files/${fileId}/versions`
      );
      if (versionsResponse.ok) {
        const versionsData = await versionsResponse.json();
        setVersions(versionsData);
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load file details"
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReprocess = async () => {
    if (!file || reprocessing) return;

    try {
      setReprocessing(true);

      const response = await fetch(
        `http://localhost:8000/files/${fileId}/reprocess`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (!response.ok) {
        throw new Error(`Failed to reprocess file: ${response.statusText}`);
      }

      alert(`File "${file.CurrentName}" has been queued for reprocessing`);

      // Reload data after a delay to show updated results
      setTimeout(() => {
        loadFileDetails();
      }, 2000);
    } catch (error) {
      console.error("Failed to reprocess file:", error);
      alert(
        `Failed to reprocess file "${file.CurrentName}". Please try again.`
      );
    } finally {
      setTimeout(() => {
        setReprocessing(false);
      }, 3000); // Keep the reprocessing state for 3 seconds
    }
  };

  const formatDateTime = (dateString: string) => {
    try {
      const utcString = dateString.endsWith("Z")
        ? dateString
        : dateString + "Z";
      const utcDate = new Date(utcString);
      if (isNaN(utcDate.getTime())) return "Invalid date";
      return utcDate.toLocaleString();
    } catch {
      return "Invalid date";
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
  };

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case "completed":
        return <CheckCircle className='w-5 h-5 text-green-500' />;
      case "processing":
        return <RefreshCw className='w-5 h-5 text-blue-500 animate-spin' />;
      case "failed":
        return <XCircle className='w-5 h-5 text-red-500' />;
      default:
        return <AlertCircle className='w-5 h-5 text-yellow-500' />;
    }
  };

  if (loading) {
    return (
      <div className='min-h-screen bg-gray-50 p-6'>
        <div className='max-w-6xl mx-auto'>
          <div className='animate-pulse'>
            <div className='h-8 bg-gray-200 rounded w-1/4 mb-6'></div>
            <div className='bg-white rounded-lg shadow p-6'>
              <div className='h-6 bg-gray-200 rounded w-1/3 mb-4'></div>
              <div className='space-y-3'>
                <div className='h-4 bg-gray-200 rounded w-full'></div>
                <div className='h-4 bg-gray-200 rounded w-3/4'></div>
                <div className='h-4 bg-gray-200 rounded w-1/2'></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !file) {
    return (
      <div className='min-h-screen bg-gray-50 p-6'>
        <div className='max-w-6xl mx-auto'>
          <button
            onClick={() => router.back()}
            className='flex items-center space-x-2 text-gray-600 hover:text-gray-800 mb-6'
          >
            <ArrowLeft className='w-5 h-5' />
            <span>Back</span>
          </button>
          <div className='bg-white rounded-lg shadow p-6'>
            <div className='text-center py-8'>
              <XCircle className='w-12 h-12 text-red-500 mx-auto mb-4' />
              <h2 className='text-xl font-semibold text-gray-900 mb-2'>
                Error Loading File
              </h2>
              <p className='text-gray-600'>{error || "File not found"}</p>
              <button
                onClick={() => router.back()}
                className='mt-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700'
              >
                Go Back
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className='min-h-screen bg-gray-50 p-6'>
      <div className='max-w-6xl mx-auto'>
        {/* Header */}
        <div className='flex items-center justify-between mb-6'>
          <div className='flex items-center space-x-4'>
            <button
              onClick={() => router.back()}
              className='flex items-center space-x-2 text-gray-600 hover:text-gray-800'
            >
              <ArrowLeft className='w-5 h-5' />
              <span>Back</span>
            </button>
            <h1 className='text-2xl font-bold text-gray-900'>
              {file.CurrentName}
            </h1>
          </div>
          <button
            onClick={handleReprocess}
            disabled={reprocessing}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
              reprocessing
                ? "bg-gray-100 text-gray-400 cursor-not-allowed"
                : "bg-blue-600 text-white hover:bg-blue-700"
            }`}
          >
            <RefreshCw
              className={`w-4 h-4 ${reprocessing ? "animate-spin" : ""}`}
            />
            <span>{reprocessing ? "Reprocessing..." : "Reprocess"}</span>
          </button>
        </div>

        <div className='grid grid-cols-1 lg:grid-cols-3 gap-6'>
          {/* File Information */}
          <div className='lg:col-span-2 space-y-6'>
            <div className='bg-white rounded-lg shadow p-6'>
              <h2 className='text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2'>
                <FileText className='w-5 h-5' />
                <span>File Information</span>
              </h2>
              <div className='grid grid-cols-1 md:grid-cols-2 gap-4'>
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Original Name
                  </label>
                  <p className='text-sm text-gray-900'>{file.OriginalName}</p>
                </div>
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Current Name
                  </label>
                  <p className='text-sm text-gray-900'>{file.CurrentName}</p>
                </div>
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Status
                  </label>
                  <div className='flex items-center space-x-2'>
                    {getStatusIcon(file.Status)}
                    <span className='text-sm text-gray-900'>{file.Status}</span>
                  </div>
                </div>
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    File Type
                  </label>
                  <p className='text-sm text-gray-900'>{file.FileType}</p>
                </div>
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    File Size
                  </label>
                  <p className='text-sm text-gray-900'>
                    {formatFileSize(file.FileSize)}
                  </p>
                </div>
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Priority
                  </label>
                  <p className='text-sm text-gray-900'>{file.Priority}</p>
                </div>
                <div className='md:col-span-2'>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Input Path
                  </label>
                  <p className='text-sm text-gray-900 break-all'>
                    {file.InputPath}
                  </p>
                </div>
                {file.OutputPath && (
                  <div className='md:col-span-2'>
                    <label className='block text-sm font-medium text-gray-500 mb-1'>
                      Output Path
                    </label>
                    <p className='text-sm text-gray-900 break-all'>
                      {file.OutputPath}
                    </p>
                  </div>
                )}
                <div>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Added
                  </label>
                  <p className='text-sm text-gray-900'>
                    {formatDateTime(file.TimestampAdded)}
                  </p>
                </div>
                {file.TimestampProcessed && (
                  <div>
                    <label className='block text-sm font-medium text-gray-500 mb-1'>
                      Processed
                    </label>
                    <p className='text-sm text-gray-900'>
                      {formatDateTime(file.TimestampProcessed)}
                    </p>
                  </div>
                )}
                <div className='md:col-span-2'>
                  <label className='block text-sm font-medium text-gray-500 mb-1'>
                    Content Hash
                  </label>
                  <p className='text-sm text-gray-900 font-mono break-all'>
                    {file.ContentHash}
                  </p>
                </div>
              </div>
            </div>

            {/* AI Suggestions History */}
            <div className='bg-white rounded-lg shadow p-6'>
              <h2 className='text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2'>
                <Tag className='w-5 h-5' />
                <span>AI Suggestions History</span>
                <span className='text-sm font-normal text-gray-500'>
                  ({suggestions.length})
                </span>
              </h2>
              {suggestions.length === 0 ? (
                <p className='text-gray-500 text-center py-4'>
                  No AI suggestions yet
                </p>
              ) : (
                <div className='space-y-4'>
                  {suggestions.map((suggestion, index) => (
                    <div
                      key={suggestion.SuggestionID}
                      className='border rounded-lg p-4'
                    >
                      <div className='flex items-center justify-between mb-3'>
                        <div className='flex items-center space-x-2'>
                          <span className='text-sm font-medium text-gray-900'>
                            Suggestion #{suggestions.length - index}
                          </span>
                          {suggestion.IsApplied && (
                            <span className='px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full'>
                              Applied
                            </span>
                          )}
                        </div>
                        <span className='text-xs text-gray-500'>
                          {formatDateTime(suggestion.CreatedAt)}
                        </span>
                      </div>
                      <div className='grid grid-cols-1 md:grid-cols-2 gap-3 text-sm'>
                        <div>
                          <label className='block font-medium text-gray-500 mb-1'>
                            Suggested Name
                          </label>
                          <p className='text-gray-900'>
                            {suggestion.SuggestedName}
                          </p>
                        </div>
                        <div>
                          <label className='block font-medium text-gray-500 mb-1'>
                            Suggested Path
                          </label>
                          <p className='text-gray-900'>
                            {suggestion.SuggestedPath}
                          </p>
                        </div>
                        <div className='md:col-span-2'>
                          <label className='block font-medium text-gray-500 mb-1'>
                            Tags
                          </label>
                          <p className='text-gray-900'>
                            {suggestion.Tags || "None"}
                          </p>
                        </div>
                        <div className='md:col-span-2'>
                          <label className='block font-medium text-gray-500 mb-1'>
                            Summary
                          </label>
                          <p className='text-gray-900'>{suggestion.Summary}</p>
                        </div>
                        <div className='md:col-span-2'>
                          <details className='mt-2'>
                            <summary className='cursor-pointer text-sm font-medium text-gray-500 hover:text-gray-700'>
                              Raw AI Response
                            </summary>
                            <pre className='mt-2 p-3 bg-gray-50 rounded text-xs overflow-x-auto'>
                              {suggestion.RawResponse}
                            </pre>
                          </details>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Sidebar */}
          <div className='space-y-6'>
            {/* Version History */}
            <div className='bg-white rounded-lg shadow p-6'>
              <h2 className='text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2'>
                <Clock className='w-5 h-5' />
                <span>Version History</span>
                <span className='text-sm font-normal text-gray-500'>
                  ({versions.length})
                </span>
              </h2>
              {versions.length === 0 ? (
                <p className='text-gray-500 text-center py-4'>
                  No versions yet
                </p>
              ) : (
                <div className='space-y-3'>
                  {versions.map((version, index) => (
                    <div
                      key={version.VersionID}
                      className='border-l-4 border-blue-500 pl-3'
                    >
                      <div className='flex items-center justify-between mb-1'>
                        <span className='text-sm font-medium text-gray-900'>
                          Version #{versions.length - index}
                        </span>
                        <span className='text-xs text-gray-500'>
                          {formatDateTime(version.CreatedAt)}
                        </span>
                      </div>
                      <div className='text-xs text-gray-600'>
                        <div className='mb-1'>
                          <span className='font-medium'>From:</span>{" "}
                          {version.PreviousName}
                        </div>
                        <div className='mb-1'>
                          <span className='font-medium'>To:</span>{" "}
                          {version.NewName}
                        </div>
                        <div>
                          <span className='font-medium'>Type:</span>{" "}
                          {version.ChangeType}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Quick Actions */}
            <div className='bg-white rounded-lg shadow p-6'>
              <h2 className='text-lg font-semibold text-gray-900 mb-4'>
                Quick Actions
              </h2>
              <div className='space-y-3'>
                <button
                  onClick={handleReprocess}
                  disabled={reprocessing}
                  className={`w-full flex items-center justify-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
                    reprocessing
                      ? "bg-gray-100 text-gray-400 cursor-not-allowed"
                      : "bg-blue-600 text-white hover:bg-blue-700"
                  }`}
                >
                  <RefreshCw
                    className={`w-4 h-4 ${reprocessing ? "animate-spin" : ""}`}
                  />
                  <span>
                    {reprocessing ? "Reprocessing..." : "Reprocess File"}
                  </span>
                </button>
                <button
                  onClick={() => window.open(file.InputPath, "_blank")}
                  className='w-full flex items-center justify-center space-x-2 px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50'
                >
                  <FileText className='w-4 h-4' />
                  <span>View File</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
