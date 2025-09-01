"use client";

import { useState, useEffect, useCallback } from "react";

interface Prompts {
  system_prompt: string;
  user_prompt_template: string;
}

export default function PromptsPage() {
  const [prompts, setPrompts] = useState<Prompts>({
    system_prompt: "",
    user_prompt_template: "",
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [message, setMessage] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  const showMessage = (type: "success" | "error", text: string) => {
    setMessage({ type, text });
    setTimeout(() => setMessage(null), 5000);
  };

  const loadPrompts = useCallback(async () => {
    try {
      setLoading(true);
      const response = await fetch("http://localhost:8000/prompts");
      if (!response.ok) {
        throw new Error("Failed to load prompts");
      }
      const data = await response.json();
      setPrompts(data);
    } catch (error) {
      console.error("Failed to load prompts:", error);
      showMessage("error", "Failed to load prompts");
    } finally {
      setLoading(false);
    }
  }, []);

  // Load current prompts
  useEffect(() => {
    loadPrompts();
  }, [loadPrompts]);

  const savePrompts = async () => {
    try {
      setSaving(true);
      const response = await fetch("http://localhost:8000/prompts", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(prompts),
      });

      if (!response.ok) {
        throw new Error("Failed to save prompts");
      }

      const updatedPrompts = await response.json();
      setPrompts(updatedPrompts);

      showMessage("success", "Prompts updated successfully");
    } catch (error) {
      console.error("Failed to save prompts:", error);
      showMessage("error", "Failed to save prompts");
    } finally {
      setSaving(false);
    }
  };

  const resetPrompts = async () => {
    if (
      !confirm(
        "Are you sure you want to reset prompts to defaults? This will overwrite your current settings."
      )
    ) {
      return;
    }

    try {
      setResetting(true);
      const response = await fetch("http://localhost:8000/prompts/reset", {
        method: "POST",
      });

      if (!response.ok) {
        throw new Error("Failed to reset prompts");
      }

      const resetPrompts = await response.json();
      setPrompts(resetPrompts);

      showMessage("success", "Prompts reset to defaults");
    } catch (error) {
      console.error("Failed to reset prompts:", error);
      showMessage("error", "Failed to reset prompts");
    } finally {
      setResetting(false);
    }
  };

  if (loading) {
    return (
      <div className='container mx-auto px-6 py-8'>
        <div className='flex items-center justify-center min-h-[400px]'>
          <div className='text-center'>
            <div className='animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto'></div>
            <p className='mt-4 text-gray-600'>Loading prompts...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className='container mx-auto px-6 py-8 max-w-5xl'>
      <div className='mb-8'>
        <h1 className='text-3xl font-bold text-gray-900'>AI Prompt Settings</h1>
        <p className='text-gray-600 mt-2'>
          Customize how the AI analyzes and suggests filenames and folder
          structures
        </p>
      </div>

      {message && (
        <div
          className={`mb-6 p-4 rounded-lg ${
            message.type === "success"
              ? "bg-green-50 border border-green-200 text-green-800"
              : "bg-red-50 border border-red-200 text-red-800"
          }`}
        >
          {message.text}
        </div>
      )}

      <div className='bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6'>
        <div className='flex'>
          <div className='flex-shrink-0'>
            <svg
              className='h-5 w-5 text-blue-400'
              viewBox='0 0 20 20'
              fill='currentColor'
            >
              <path
                fillRule='evenodd'
                d='M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z'
                clipRule='evenodd'
              />
            </svg>
          </div>
          <div className='ml-3'>
            <p className='text-sm text-blue-700'>
              The user prompt template supports placeholders:{" "}
              <code className='bg-blue-100 px-1 rounded'>{"{filename}"}</code>,{" "}
              <code className='bg-blue-100 px-1 rounded'>{"{file_type}"}</code>,
              and{" "}
              <code className='bg-blue-100 px-1 rounded'>{"{content}"}</code>
            </p>
          </div>
        </div>
      </div>

      <div className='space-y-8'>
        <div className='bg-white shadow rounded-lg'>
          <div className='px-6 py-4 border-b border-gray-200'>
            <h2 className='text-xl font-semibold text-gray-900'>
              System Prompt
            </h2>
            <p className='text-sm text-gray-600 mt-1'>
              The system-level instruction that defines the AI&apos;s role and
              behavior
            </p>
          </div>
          <div className='px-6 py-4'>
            <label
              htmlFor='system-prompt'
              className='block text-sm font-medium text-gray-700 mb-2'
            >
              System Prompt
            </label>
            <textarea
              id='system-prompt'
              rows={4}
              className='block w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
              placeholder='Enter system prompt...'
              value={prompts.system_prompt}
              onChange={(e) =>
                setPrompts({ ...prompts, system_prompt: e.target.value })
              }
            />
          </div>
        </div>

        <div className='bg-white shadow rounded-lg'>
          <div className='px-6 py-4 border-b border-gray-200'>
            <h2 className='text-xl font-semibold text-gray-900'>
              User Prompt Template
            </h2>
            <p className='text-sm text-gray-600 mt-1'>
              The template used for analyzing each file. Use placeholders for
              dynamic content.
            </p>
          </div>
          <div className='px-6 py-4'>
            <label
              htmlFor='user-prompt'
              className='block text-sm font-medium text-gray-700 mb-2'
            >
              User Prompt Template
            </label>
            <textarea
              id='user-prompt'
              rows={18}
              className='block w-full border border-gray-300 rounded-md px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
              placeholder='Enter user prompt template...'
              value={prompts.user_prompt_template}
              onChange={(e) =>
                setPrompts({ ...prompts, user_prompt_template: e.target.value })
              }
            />
            <p className='text-sm text-gray-500 mt-2'>
              Available placeholders:{" "}
              <code className='bg-gray-100 px-1 rounded'>{"{filename}"}</code>,{" "}
              <code className='bg-gray-100 px-1 rounded'>{"{file_type}"}</code>,{" "}
              <code className='bg-gray-100 px-1 rounded'>{"{content}"}</code>
            </p>
          </div>
        </div>

        <div className='flex justify-between items-center pt-6'>
          <button
            onClick={resetPrompts}
            disabled={resetting || saving}
            className='inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed'
          >
            {resetting ? (
              <div className='animate-spin rounded-full h-4 w-4 border-b-2 border-gray-600 mr-2'></div>
            ) : (
              <svg
                className='mr-2 h-4 w-4'
                fill='none'
                stroke='currentColor'
                viewBox='0 0 24 24'
              >
                <path
                  strokeLinecap='round'
                  strokeLinejoin='round'
                  strokeWidth='2'
                  d='M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15'
                />
              </svg>
            )}
            Reset to Defaults
          </button>

          <button
            onClick={savePrompts}
            disabled={saving || resetting}
            className='inline-flex items-center px-6 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed'
          >
            {saving ? (
              <div className='animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2'></div>
            ) : (
              <svg
                className='mr-2 h-4 w-4'
                fill='none'
                stroke='currentColor'
                viewBox='0 0 24 24'
              >
                <path
                  strokeLinecap='round'
                  strokeLinejoin='round'
                  strokeWidth='2'
                  d='M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4'
                />
              </svg>
            )}
            Save Changes
          </button>
        </div>
      </div>
    </div>
  );
}
