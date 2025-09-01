"use client";

import { useState } from "react";
import { useFiles, useSearchFiles } from "@/hooks/useFiles";
import {
  formatDateTime,
  formatRelativeTime,
  formatFileSize,
  getStatusColor,
  getPriorityColor,
  truncateText,
} from "@/lib/utils";
import {
  ChevronDown,
  ChevronRight,
  Eye,
  Tag,
  Clock,
  FileText,
  RefreshCw,
  ExternalLink,
} from "lucide-react";
import { FileWithSuggestions } from "@/types";

interface FileTableProps {
  statusFilter: string;
  searchMode: boolean;
}

export function FileTable({ statusFilter, searchMode }: FileTableProps) {
  const [expandedRows, setExpandedRows] = useState<Set<number>>(new Set());
  const [selectedFiles, setSelectedFiles] = useState<Set<number>>(new Set());
  const [reprocessingFiles, setReprocessingFiles] = useState<Set<number>>(
    new Set()
  );

  const { files, isLoading, error, refetch } = useFiles(
    statusFilter || undefined
  );
  const { searchResults } = useSearchFiles();

  const displayFiles = searchMode ? searchResults : files;

  const toggleRowExpansion = (fileId: number) => {
    const newExpanded = new Set(expandedRows);
    if (newExpanded.has(fileId)) {
      newExpanded.delete(fileId);
    } else {
      newExpanded.add(fileId);
    }
    setExpandedRows(newExpanded);
  };

  const toggleFileSelection = (fileId: number) => {
    const newSelected = new Set(selectedFiles);
    if (newSelected.has(fileId)) {
      newSelected.delete(fileId);
    } else {
      newSelected.add(fileId);
    }
    setSelectedFiles(newSelected);
  };

  const handleReprocess = async (fileId: number, fileName: string) => {
    if (reprocessingFiles.has(fileId)) {
      return; // Already reprocessing
    }

    try {
      setReprocessingFiles((prev) => new Set(prev).add(fileId));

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

      const result = await response.json();

      // Show success message (you could use a toast library here)
      alert(`File "${fileName}" has been queued for reprocessing`);

      // Refetch the files to update the status
      refetch();
    } catch (error) {
      console.error("Failed to reprocess file:", error);
      alert(`Failed to reprocess file "${fileName}". Please try again.`);
    } finally {
      setReprocessingFiles((prev) => {
        const newSet = new Set(prev);
        newSet.delete(fileId);
        return newSet;
      });
    }
  };

  if (isLoading) {
    return (
      <div className='card p-6'>
        <div className='animate-pulse space-y-4'>
          {[...Array(5)].map((_, i) => (
            <div key={i} className='h-12 bg-gray-200 rounded'></div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className='card p-6'>
        <div className='text-center text-red-600'>
          Failed to load files. Please try again.
        </div>
      </div>
    );
  }

  return (
    <div className='card overflow-hidden'>
      <div className='px-6 py-4 border-b border-gray-200'>
        <div className='flex justify-between items-center'>
          <h2 className='text-lg font-semibold text-gray-900'>
            Files ({displayFiles.length})
          </h2>

          {selectedFiles.size > 0 && (
            <div className='flex items-center space-x-2'>
              <span className='text-sm text-gray-600'>
                {selectedFiles.size} selected
              </span>
              <button
                onClick={() => setSelectedFiles(new Set())}
                className='btn btn-secondary text-xs'
              >
                Clear Selection
              </button>
            </div>
          )}
        </div>
      </div>

      <div className='w-full'>
        <div className='overflow-x-auto'>
          <table className='w-full' data-testid='file-table'>
            <thead className='bg-gray-50'>
              <tr>
                <th className='px-2 py-3 text-left' style={{ width: "32px" }}>
                  <input
                    type='checkbox'
                    onChange={(e) => {
                      if (e.target.checked) {
                        setSelectedFiles(
                          new Set(displayFiles.map((f) => f.FileID))
                        );
                      } else {
                        setSelectedFiles(new Set());
                      }
                    }}
                    checked={
                      selectedFiles.size === displayFiles.length &&
                      displayFiles.length > 0
                    }
                  />
                </th>
                <th
                  className='px-2 py-3 text-left'
                  style={{ width: "32px" }}
                ></th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider'
                  style={{ minWidth: "180px" }}
                >
                  File Name
                </th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider'
                  style={{ width: "80px" }}
                >
                  Status
                </th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider hidden md:table-cell'
                  style={{ width: "80px" }}
                >
                  Priority
                </th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider hidden lg:table-cell'
                  style={{ width: "60px" }}
                >
                  Type
                </th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider hidden lg:table-cell'
                  style={{ width: "80px" }}
                >
                  Size
                </th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider'
                  style={{ width: "120px" }}
                >
                  Added
                </th>
                <th
                  className='px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider hidden sm:table-cell'
                  style={{ width: "100px" }}
                >
                  AI Suggestions
                </th>
              </tr>
            </thead>
            <tbody className='bg-white divide-y divide-gray-200'>
              {displayFiles.map((file) => (
                <FileRow
                  key={file.FileID}
                  file={file}
                  isExpanded={expandedRows.has(file.FileID)}
                  isSelected={selectedFiles.has(file.FileID)}
                  isReprocessing={reprocessingFiles.has(file.FileID)}
                  onToggleExpansion={() => toggleRowExpansion(file.FileID)}
                  onToggleSelection={() => toggleFileSelection(file.FileID)}
                  onReprocess={() =>
                    handleReprocess(file.FileID, file.CurrentName)
                  }
                />
              ))}
            </tbody>
          </table>
        </div>

        {displayFiles.length === 0 && (
          <div className='text-center py-12'>
            <FileText className='mx-auto h-12 w-12 text-gray-400' />
            <h3 className='mt-2 text-sm font-medium text-gray-900'>
              No files found
            </h3>
            <p className='mt-1 text-sm text-gray-500'>
              {searchMode
                ? "Try a different search term"
                : "Upload some files to get started"}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

interface FileRowProps {
  file: FileWithSuggestions;
  isExpanded: boolean;
  isSelected: boolean;
  isReprocessing: boolean;
  onToggleExpansion: () => void;
  onToggleSelection: () => void;
  onReprocess: () => void;
}

function FileRow({
  file,
  isExpanded,
  isSelected,
  isReprocessing,
  onToggleExpansion,
  onToggleSelection,
  onReprocess,
}: FileRowProps) {
  const latestSuggestion = file.ai_suggestions?.[0];

  return (
    <>
      <tr className={`hover:bg-gray-50 ${isSelected ? "bg-blue-50" : ""}`}>
        <td className='px-2 py-4 whitespace-nowrap'>
          <input
            type='checkbox'
            checked={isSelected}
            onChange={onToggleSelection}
          />
        </td>
        <td className='px-2 py-4 whitespace-nowrap'>
          <button
            onClick={onToggleExpansion}
            className='text-gray-400 hover:text-gray-600'
          >
            {isExpanded ? (
              <ChevronDown className='w-4 h-4' />
            ) : (
              <ChevronRight className='w-4 h-4' />
            )}
          </button>
        </td>
        <td className='px-3 py-4' style={{ maxWidth: "180px" }}>
          <div className='w-full'>
            <div className='flex items-center space-x-1'>
              <div
                className='font-medium text-blue-600 hover:text-blue-800 truncate cursor-pointer'
                title={`Click to view details: ${file.CurrentName}`}
                onClick={() => window.open(`/files/${file.FileID}`, "_blank")}
              >
                {file.CurrentName}
              </div>
              <ExternalLink
                className='w-3 h-3 text-gray-400 hover:text-blue-600 cursor-pointer'
                onClick={() => window.open(`/files/${file.FileID}`, "_blank")}
              />
            </div>
            {file.OriginalName !== file.CurrentName && (
              <div
                className='text-xs text-gray-500 truncate'
                title={`Original: ${file.OriginalName}`}
              >
                Original: {file.OriginalName}
              </div>
            )}
          </div>
        </td>
        <td className='px-3 py-4 whitespace-nowrap'>
          <div className='flex items-center space-x-2'>
            <span
              className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(
                file.Status
              )}`}
            >
              {file.Status}
            </span>
            {isReprocessing && (
              <div className='flex items-center space-x-1'>
                <div className='w-16 h-2 bg-gray-200 rounded-full overflow-hidden'>
                  <div className='h-full bg-blue-500 rounded-full animate-pulse w-full'></div>
                </div>
                <span className='text-xs text-blue-600'>Reprocessing...</span>
              </div>
            )}
          </div>
        </td>
        <td className='px-3 py-4 whitespace-nowrap hidden md:table-cell'>
          <span
            className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getPriorityColor(
              file.Priority
            )}`}
          >
            {file.Priority}
          </span>
        </td>
        <td className='px-3 py-4 whitespace-nowrap hidden lg:table-cell'>
          <span className='text-gray-600 uppercase text-xs font-medium'>
            {file.FileType}
          </span>
        </td>
        <td className='px-3 py-4 whitespace-nowrap text-gray-600 text-sm hidden lg:table-cell'>
          {formatFileSize(file.FileSize)}
        </td>
        <td className='px-3 py-4 whitespace-nowrap text-gray-600 text-sm'>
          <div title={formatDateTime(file.TimestampAdded)}>
            {formatRelativeTime(file.TimestampAdded)}
          </div>
        </td>
        <td className='px-3 py-4 whitespace-nowrap hidden sm:table-cell'>
          <div className='flex items-center space-x-2'>
            {latestSuggestion ? (
              <div className='flex items-center space-x-1'>
                <Eye className='w-3 h-3 text-green-500' />
                <span className='text-xs text-green-600'>Available</span>
              </div>
            ) : (
              <span className='text-xs text-gray-400'>None</span>
            )}
            <button
              onClick={onReprocess}
              disabled={isReprocessing || file.Status === "processing"}
              className={`p-1 rounded hover:bg-gray-100 transition-colors ${
                isReprocessing || file.Status === "processing"
                  ? "opacity-50 cursor-not-allowed"
                  : "text-blue-600 hover:text-blue-800"
              }`}
              title={
                isReprocessing
                  ? "Reprocessing..."
                  : file.Status === "processing"
                  ? "Already processing"
                  : "Reprocess with AI"
              }
            >
              <RefreshCw
                className={`w-3 h-3 ${isReprocessing ? "animate-spin" : ""}`}
              />
            </button>
          </div>
        </td>
      </tr>

      {/* Expanded Row */}
      {isExpanded && (
        <tr>
          <td colSpan={9} className='bg-gray-50 px-6 py-4'>
            <FileDetails file={file} />
          </td>
        </tr>
      )}
    </>
  );
}

function FileDetails({ file }: { file: FileWithSuggestions }) {
  const latestSuggestion = file.ai_suggestions?.[0];

  return (
    <div className='space-y-4 max-w-full'>
      {/* File Information */}
      <div className='grid grid-cols-1 lg:grid-cols-2 gap-4'>
        <div>
          <h4 className='text-sm font-medium text-gray-900 mb-2'>
            File Information
          </h4>
          <dl className='space-y-1 text-sm'>
            <div className='flex flex-col sm:flex-row sm:justify-between'>
              <dt className='text-gray-500'>Input Path:</dt>
              <dd className='text-gray-900 font-mono text-xs break-all'>
                {file.InputPath}
              </dd>
            </div>
            {file.OutputPath && (
              <div className='flex flex-col sm:flex-row sm:justify-between'>
                <dt className='text-gray-500'>Output Path:</dt>
                <dd className='text-gray-900 font-mono text-xs break-all'>
                  {file.OutputPath}
                </dd>
              </div>
            )}
            <div className='flex flex-col sm:flex-row sm:justify-between'>
              <dt className='text-gray-500'>Content Hash:</dt>
              <dd className='text-gray-900 font-mono text-xs break-all'>
                {file.ContentHash ? truncateText(file.ContentHash, 32) : "N/A"}
              </dd>
            </div>
            {file.TimestampProcessed && (
              <div className='flex flex-col sm:flex-row sm:justify-between'>
                <dt className='text-gray-500'>Processed:</dt>
                <dd className='text-gray-900'>
                  {formatDateTime(file.TimestampProcessed)}
                </dd>
              </div>
            )}
          </dl>
        </div>

        {/* AI Suggestions */}
        {latestSuggestion && (
          <div>
            <h4 className='text-sm font-medium text-gray-900 mb-2 flex items-center'>
              <Tag className='w-4 h-4 mr-1' />
              AI Suggestions
            </h4>
            <div className='space-y-2 text-sm'>
              {latestSuggestion.SuggestedName && (
                <div>
                  <span className='text-gray-500'>Suggested Name:</span>
                  <div className='font-medium text-gray-900 mt-1 break-all'>
                    {latestSuggestion.SuggestedName}
                  </div>
                </div>
              )}
              {latestSuggestion.SuggestedPath && (
                <div>
                  <span className='text-gray-500'>Suggested Path:</span>
                  <div className='font-medium text-gray-900 mt-1 break-all'>
                    {latestSuggestion.SuggestedPath}
                  </div>
                </div>
              )}
              {latestSuggestion.Tags && (
                <div>
                  <span className='text-gray-500'>Tags:</span>
                  <div className='flex flex-wrap gap-1 mt-1'>
                    {latestSuggestion.Tags.split(",").map((tag, index) => (
                      <span
                        key={index}
                        className='inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800'
                      >
                        {tag.trim()}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {latestSuggestion.Summary && (
                <div>
                  <span className='text-gray-500'>Summary:</span>
                  <div className='text-gray-900 mt-1'>
                    {latestSuggestion.Summary}
                  </div>
                </div>
              )}
              <div className='flex items-center justify-between pt-2'>
                <span
                  className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    latestSuggestion.Applied
                      ? "bg-green-100 text-green-800"
                      : "bg-gray-100 text-gray-800"
                  }`}
                >
                  {latestSuggestion.Applied ? "Applied" : "Not Applied"}
                </span>
                <span className='text-xs text-gray-500'>
                  {formatRelativeTime(latestSuggestion.Timestamp)}
                </span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Version History */}
      {file.versions && file.versions.length > 0 && (
        <div>
          <h4 className='text-sm font-medium text-gray-900 mb-2 flex items-center'>
            <Clock className='w-4 h-4 mr-1' />
            Version History ({file.versions.length})
          </h4>
          <div className='space-y-2'>
            {file.versions.slice(0, 3).map((version) => (
              <div
                key={version.VersionID}
                className='text-sm border-l-2 border-gray-200 pl-3'
              >
                <div className='flex flex-col sm:flex-row sm:justify-between sm:items-start'>
                  <div className='flex-1'>
                    <span className='font-medium text-gray-900'>
                      {version.ChangeType}
                    </span>
                    {version.PreviousName && version.NewName && (
                      <div className='text-gray-600 mt-1 break-all'>
                        {version.PreviousName} → {version.NewName}
                      </div>
                    )}
                  </div>
                  <span className='text-xs text-gray-500 mt-1 sm:mt-0'>
                    {formatRelativeTime(version.Timestamp)}
                  </span>
                </div>
              </div>
            ))}
            {file.versions.length > 3 && (
              <div className='text-xs text-gray-500 pl-3'>
                ... and {file.versions.length - 3} more changes
              </div>
            )}
          </div>
        </div>
      )}

      {/* Raw AI Response */}
      {latestSuggestion?.RawResponse && (
        <div>
          <h4 className='text-sm font-medium text-gray-900 mb-2'>
            Raw AI Response
          </h4>
          <div className='bg-gray-100 rounded-md p-3 text-xs font-mono text-gray-700 max-h-32 overflow-y-auto break-all'>
            {latestSuggestion.RawResponse}
          </div>
        </div>
      )}
    </div>
  );
}
