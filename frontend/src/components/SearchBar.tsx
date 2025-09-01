"use client";

import { useState } from "react";
import { useSearchFiles } from "@/hooks/useFiles";
import { Search, X } from "lucide-react";

interface SearchBarProps {
  searchMode: boolean;
  setSearchMode: (mode: boolean) => void;
}

export function SearchBar({ searchMode, setSearchMode }: SearchBarProps) {
  const { query, setQuery, searchResults, isSearching } = useSearchFiles();

  const handleClearSearch = () => {
    setQuery("");
    setSearchMode(false);
  };

  return (
    <div className='relative'>
      <div className='relative'>
        <Search className='absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4' />
        <input
          type='text'
          placeholder='Search files by name...'
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setSearchMode(e.target.value.length > 0);
          }}
          className='input pl-10 pr-10'
        />
        {query && (
          <button
            onClick={handleClearSearch}
            className='absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600'
          >
            <X className='w-4 h-4' />
          </button>
        )}
      </div>

      {searchMode && query.length > 2 && (
        <div className='absolute top-full left-0 right-0 mt-1 bg-white border border-gray-200 rounded-md shadow-lg z-10 max-h-64 overflow-y-auto'>
          {isSearching ? (
            <div className='p-4 text-center text-gray-500'>
              <Search className='w-5 h-5 animate-spin mx-auto mb-2' />
              Searching...
            </div>
          ) : searchResults.length > 0 ? (
            <div className='py-2'>
              <div className='px-3 py-2 text-xs font-medium text-gray-500 uppercase tracking-wider'>
                Search Results ({searchResults.length})
              </div>
              {searchResults.map((file) => (
                <div
                  key={file.FileID}
                  className='px-3 py-2 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-b-0'
                >
                  <div className='flex items-center justify-between'>
                    <div>
                      <p className='text-sm font-medium text-gray-900'>
                        {file.CurrentName}
                      </p>
                      <p className='text-xs text-gray-500'>
                        {file.OriginalName}
                      </p>
                    </div>
                    <span className={`badge ${getStatusColor(file.Status)}`}>
                      {file.Status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className='p-4 text-center text-gray-500'>
              No files found matching &quot;{query}&quot;
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function getStatusColor(status: string): string {
  switch (status.toLowerCase()) {
    case "pending":
      return "bg-yellow-100 text-yellow-800";
    case "processing":
      return "bg-blue-100 text-blue-800";
    case "completed":
      return "bg-green-100 text-green-800";
    case "failed":
      return "bg-red-100 text-red-800";
    default:
      return "bg-gray-100 text-gray-800";
  }
}
