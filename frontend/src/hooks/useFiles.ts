import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "react-query";
import { fileAPI } from "@/lib/api";
import { FileWithSuggestions } from "@/types";
import toast from "react-hot-toast";

export function useFiles(status?: string) {
  const [skip, setSkip] = useState(0);
  const [limit] = useState(100);

  const {
    data: files = [],
    isLoading,
    error,
    refetch,
  } = useQuery(
    ["files", skip, limit, status],
    () => fileAPI.getFiles(skip, limit, status),
    {
      refetchInterval: 5000, // Refetch every 5 seconds
      staleTime: 2000,
    }
  );

  return {
    files,
    isLoading,
    error,
    refetch,
    skip,
    setSkip,
    limit,
  };
}

export function useFile(fileId: number) {
  return useQuery(["file", fileId], () => fileAPI.getFile(fileId), {
    enabled: !!fileId,
    refetchInterval: 5000,
  });
}

export function useUploadFiles() {
  const queryClient = useQueryClient();

  return useMutation(
    ({ files, priority }: { files: File[]; priority?: number }) =>
      fileAPI.uploadFiles(files, priority),
    {
      onSuccess: (data) => {
        toast.success(data.message);
        queryClient.invalidateQueries(["files"]);
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || "Upload failed");
      },
    }
  );
}

export function useProcessFiles() {
  const queryClient = useQueryClient();

  return useMutation(
    ({ fileIds, priority }: { fileIds?: number[]; priority?: number }) =>
      fileAPI.processFiles(fileIds, priority),
    {
      onSuccess: (data) => {
        toast.success(data.message);
        queryClient.invalidateQueries(["files"]);
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || "Processing failed");
      },
    }
  );
}

export function useSearchFiles() {
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");

  // Debounce search query
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedQuery(query);
    }, 300);

    return () => clearTimeout(timer);
  }, [query]);

  const {
    data: searchResults = [],
    isLoading: isSearching,
    error: searchError,
  } = useQuery(
    ["search", debouncedQuery],
    () => fileAPI.searchFiles(debouncedQuery),
    {
      enabled: debouncedQuery.length > 2,
      staleTime: 30000,
    }
  );

  return {
    query,
    setQuery,
    searchResults,
    isSearching,
    searchError,
  };
}
