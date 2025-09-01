"use client";

import { useState } from "react";
import { Header } from "@/components/Header";
import { StatsCards } from "@/components/StatsCards";
import { FileUpload } from "@/components/FileUpload";
import { FileTable } from "@/components/FileTable";
import { SettingsPanel } from "@/components/SettingsPanel";
import { SearchBar } from "@/components/SearchBar";

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<"files" | "settings">("files");
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [searchMode, setSearchMode] = useState(false);

  return (
    <div className='min-h-screen bg-gray-50'>
      <Header />

      <div className='max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8'>
        {/* Stats Cards */}
        <StatsCards />

        {/* Navigation Tabs */}
        <div className='mt-8'>
          <nav className='flex space-x-8'>
            <button
              onClick={() => setActiveTab("files")}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === "files"
                  ? "border-primary-500 text-primary-600"
                  : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
              }`}
            >
              File Management
            </button>
            <button
              onClick={() => setActiveTab("settings")}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === "settings"
                  ? "border-primary-500 text-primary-600"
                  : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
              }`}
            >
              Settings
            </button>
          </nav>
        </div>

        {/* Tab Content */}
        <div className='mt-8'>
          {activeTab === "files" && (
            <div className='space-y-6'>
              {/* File Upload */}
              <FileUpload />

              {/* Search and Filters */}
              <div className='flex flex-col sm:flex-row gap-4'>
                <div className='flex-1'>
                  <SearchBar
                    searchMode={searchMode}
                    setSearchMode={setSearchMode}
                  />
                </div>

                <div className='sm:w-48'>
                  <select
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                    className='input'
                  >
                    <option value=''>All Status</option>
                    <option value='pending'>Pending</option>
                    <option value='processing'>Processing</option>
                    <option value='completed'>Completed</option>
                    <option value='failed'>Failed</option>
                  </select>
                </div>
              </div>

              {/* File Table */}
              <FileTable statusFilter={statusFilter} searchMode={searchMode} />
            </div>
          )}

          {activeTab === "settings" && <SettingsPanel />}
        </div>
      </div>
    </div>
  );
}
