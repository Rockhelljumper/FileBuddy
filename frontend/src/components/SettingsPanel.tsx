"use client";

import {
  useSettings,
  useToggleAutoApply,
  useToggleContinuousMonitor,
} from "@/hooks/useSettings";
import { useStats } from "@/hooks/useStats";
import { formatRelativeTime } from "@/lib/utils";
import { Settings, Database, Activity, Zap } from "lucide-react";

export function SettingsPanel() {
  const {
    settings,
    isLoading,
    autoApplyEnabled,
    continuousMonitoringEnabled,
    currentAIProvider,
  } = useSettings();

  const { data: stats } = useStats();
  const toggleAutoApply = useToggleAutoApply();
  const toggleContinuousMonitor = useToggleContinuousMonitor();

  if (isLoading) {
    return (
      <div className='space-y-6'>
        {[...Array(3)].map((_, i) => (
          <div key={i} className='card p-6 animate-pulse'>
            <div className='h-6 bg-gray-200 rounded w-1/3 mb-4'></div>
            <div className='space-y-2'>
              <div className='h-4 bg-gray-200 rounded w-full'></div>
              <div className='h-4 bg-gray-200 rounded w-2/3'></div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className='space-y-6'>
      {/* Application Settings */}
      <div className='card p-6'>
        <div className='flex items-center space-x-2 mb-4'>
          <Settings className='w-5 h-5 text-gray-600' />
          <h2 className='text-lg font-semibold text-gray-900'>
            Application Settings
          </h2>
        </div>

        <div className='space-y-4'>
          {/* Auto Apply Toggle */}
          <div className='flex items-center justify-between py-3 border-b border-gray-200'>
            <div>
              <h3 className='text-sm font-medium text-gray-900'>
                Auto-Apply AI Suggestions
              </h3>
              <p className='text-sm text-gray-500'>
                Automatically apply AI suggestions to organize files
              </p>
            </div>
            <ToggleSwitch
              enabled={autoApplyEnabled}
              onChange={(enabled) => toggleAutoApply.mutate(enabled)}
              disabled={toggleAutoApply.isLoading}
            />
          </div>

          {/* Continuous Monitoring Toggle */}
          <div className='flex items-center justify-between py-3 border-b border-gray-200'>
            <div>
              <h3 className='text-sm font-medium text-gray-900'>
                Continuous Folder Monitoring
              </h3>
              <p className='text-sm text-gray-500'>
                Automatically process new files added to the input folder
              </p>
            </div>
            <ToggleSwitch
              enabled={continuousMonitoringEnabled}
              onChange={(enabled) => toggleContinuousMonitor.mutate(enabled)}
              disabled={toggleContinuousMonitor.isLoading}
            />
          </div>

          {/* AI Provider */}
          <div className='flex items-center justify-between py-3'>
            <div>
              <h3 className='text-sm font-medium text-gray-900'>AI Provider</h3>
              <p className='text-sm text-gray-500'>
                Current AI service: {currentAIProvider || "Not configured"}
              </p>
            </div>
            <span className='badge bg-blue-100 text-blue-800'>
              {currentAIProvider || "None"}
            </span>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className='card p-6'>
        <div className='flex items-center space-x-2 mb-4'>
          <Activity className='w-5 h-5 text-gray-600' />
          <h2 className='text-lg font-semibold text-gray-900'>System Status</h2>
        </div>

        <div className='grid grid-cols-1 md:grid-cols-2 gap-4'>
          <div>
            <h3 className='text-sm font-medium text-gray-900 mb-2'>Database</h3>
            <div className='space-y-2 text-sm'>
              <div className='flex justify-between'>
                <span className='text-gray-500'>Total Files:</span>
                <span className='font-medium'>
                  {stats?.files?.total_files || 0}
                </span>
              </div>
              <div className='flex justify-between'>
                <span className='text-gray-500'>Completed:</span>
                <span className='font-medium text-green-600'>
                  {stats?.files?.completed || 0}
                </span>
              </div>
              <div className='flex justify-between'>
                <span className='text-gray-500'>Failed:</span>
                <span className='font-medium text-red-600'>
                  {stats?.files?.failed || 0}
                </span>
              </div>
            </div>
          </div>

          <div>
            <h3 className='text-sm font-medium text-gray-900 mb-2'>
              Queue Status
            </h3>
            <div className='space-y-2 text-sm'>
              <div className='flex justify-between'>
                <span className='text-gray-500'>Pending:</span>
                <span className='font-medium text-yellow-600'>
                  {stats?.queue?.total_pending || 0}
                </span>
              </div>
              <div className='flex justify-between'>
                <span className='text-gray-500'>Processing:</span>
                <span className='font-medium text-blue-600'>
                  {stats?.queue?.processing || 0}
                </span>
              </div>
              <div className='flex justify-between'>
                <span className='text-gray-500'>Priority Queue:</span>
                <span className='font-medium text-purple-600'>
                  {stats?.queue?.priority_queue || 0}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Configuration Details */}
      <div className='card p-6'>
        <div className='flex items-center space-x-2 mb-4'>
          <Database className='w-5 h-5 text-gray-600' />
          <h2 className='text-lg font-semibold text-gray-900'>Configuration</h2>
        </div>

        <div className='overflow-x-auto'>
          <table className='min-w-full divide-y divide-gray-200'>
            <thead>
              <tr>
                <th className='px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase'>
                  Setting
                </th>
                <th className='px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase'>
                  Value
                </th>
                <th className='px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase'>
                  Description
                </th>
                <th className='px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase'>
                  Updated
                </th>
              </tr>
            </thead>
            <tbody className='divide-y divide-gray-200'>
              {settings.map((setting) => (
                <tr key={setting.SettingID} className='hover:bg-gray-50'>
                  <td className='px-3 py-2 text-sm font-medium text-gray-900'>
                    {setting.SettingKey}
                  </td>
                  <td className='px-3 py-2 text-sm text-gray-600'>
                    <code className='bg-gray-100 px-2 py-1 rounded text-xs'>
                      {setting.SettingValue}
                    </code>
                  </td>
                  <td className='px-3 py-2 text-sm text-gray-500'>
                    {setting.Description || "No description"}
                  </td>
                  <td className='px-3 py-2 text-sm text-gray-500'>
                    {formatRelativeTime(setting.UpdatedAt)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

interface ToggleSwitchProps {
  enabled: boolean;
  onChange: (enabled: boolean) => void;
  disabled?: boolean;
}

function ToggleSwitch({
  enabled,
  onChange,
  disabled = false,
}: ToggleSwitchProps) {
  return (
    <button
      type='button'
      onClick={() => onChange(!enabled)}
      disabled={disabled}
      className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 ${
        enabled ? "bg-primary-600" : "bg-gray-200"
      } ${disabled ? "opacity-50 cursor-not-allowed" : ""}`}
    >
      <span className='sr-only'>Toggle setting</span>
      <span
        className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
          enabled ? "translate-x-5" : "translate-x-0"
        }`}
      />
    </button>
  );
}
