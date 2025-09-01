import { useQuery, useMutation, useQueryClient } from "react-query";
import { settingsAPI } from "@/lib/api";
import { Setting } from "@/types";
import toast from "react-hot-toast";

export function useSettings() {
  const {
    data: settings = [],
    isLoading,
    error,
    refetch,
  } = useQuery("settings", settingsAPI.getSettings, {
    staleTime: 30000,
  });

  // Helper to get specific setting value
  const getSetting = (key: string): string | undefined => {
    const setting = settings.find((s) => s.SettingKey === key);
    return setting?.SettingValue;
  };

  // Helper to check boolean settings
  const getBooleanSetting = (key: string): boolean => {
    const value = getSetting(key);
    return value?.toLowerCase() === "true";
  };

  return {
    settings,
    isLoading,
    error,
    refetch,
    getSetting,
    getBooleanSetting,
    autoApplyEnabled: getBooleanSetting("auto_apply_suggestions"),
    continuousMonitoringEnabled: getBooleanSetting("continuous_monitoring"),
    currentAIProvider: getSetting("ai_provider"),
  };
}

export function useToggleAutoApply() {
  const queryClient = useQueryClient();

  return useMutation(
    (enabled: boolean) => settingsAPI.toggleAutoApply(enabled),
    {
      onSuccess: (data) => {
        toast.success(data.message);
        queryClient.invalidateQueries("settings");
      },
      onError: (error: any) => {
        toast.error(
          error.response?.data?.detail || "Failed to toggle auto-apply"
        );
      },
    }
  );
}

export function useToggleContinuousMonitor() {
  const queryClient = useQueryClient();

  return useMutation(
    (enabled: boolean) => settingsAPI.toggleContinuousMonitor(enabled),
    {
      onSuccess: (data) => {
        toast.success(data.message);
        queryClient.invalidateQueries("settings");
      },
      onError: (error: any) => {
        toast.error(
          error.response?.data?.detail || "Failed to toggle monitoring"
        );
      },
    }
  );
}

export function useSetAIProvider() {
  const queryClient = useQueryClient();

  return useMutation(
    (provider: string) => settingsAPI.setAIProvider(provider),
    {
      onSuccess: (data) => {
        toast.success(data.message);
        queryClient.invalidateQueries("settings");
      },
      onError: (error: any) => {
        toast.error(
          error.response?.data?.detail || "Failed to set AI provider"
        );
      },
    }
  );
}
