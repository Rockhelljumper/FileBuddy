import { useQuery } from "react-query";
import { statsAPI } from "@/lib/api";

export function useStats() {
  return useQuery("stats", statsAPI.getStats, {
    refetchInterval: 5000, // Refetch every 5 seconds
    staleTime: 2000,
  });
}

export function useQueueStatus() {
  return useQuery("queue-status", statsAPI.getQueueStatus, {
    refetchInterval: 2000, // Refetch every 2 seconds
    staleTime: 1000,
  });
}

export function useHealthCheck() {
  return useQuery("health", statsAPI.healthCheck, {
    refetchInterval: 10000, // Refetch every 10 seconds
    staleTime: 5000,
  });
}
