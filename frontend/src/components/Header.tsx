"use client";

import { useHealthCheck } from "@/hooks/useStats";
import { FileText, Activity, AlertCircle, Settings } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

export function Header() {
  const { data: health, isLoading: healthLoading } = useHealthCheck();
  const pathname = usePathname();

  const getStatusIndicator = () => {
    if (healthLoading) {
      return <Activity className='w-4 h-4 text-yellow-500 animate-spin' />;
    }

    if (health?.status === "healthy") {
      return (
        <div className='w-3 h-3 bg-green-500 rounded-full animate-pulse' />
      );
    }

    return <AlertCircle className='w-4 h-4 text-red-500' />;
  };

  return (
    <header className='bg-white shadow-sm border-b border-gray-200'>
      <div className='max-w-7xl mx-auto px-4 sm:px-6 lg:px-8'>
        <div className='flex justify-between items-center py-4'>
          <div className='flex items-center space-x-8'>
            <Link href='/' className='flex items-center space-x-3'>
              <FileText className='w-8 h-8 text-blue-600' />
              <div>
                <h1 className='text-2xl font-bold text-gray-900'>FileBuddy</h1>
                <p className='text-sm text-gray-500'>
                  AI-Powered File Management
                </p>
              </div>
            </Link>

            <nav className='flex items-center space-x-6'>
              <Link
                href='/'
                className={`text-sm font-medium transition-colors hover:text-blue-600 ${
                  pathname === "/" ? "text-blue-600" : "text-gray-600"
                }`}
              >
                Files
              </Link>
              <Link
                href='/prompts'
                className={`flex items-center space-x-1 text-sm font-medium transition-colors hover:text-blue-600 ${
                  pathname === "/prompts" ? "text-blue-600" : "text-gray-600"
                }`}
              >
                <Settings className='w-4 h-4' />
                <span>AI Prompts</span>
              </Link>
            </nav>
          </div>

          <div className='flex items-center space-x-4'>
            <div className='flex items-center space-x-2'>
              {getStatusIndicator()}
              <span className='text-sm text-gray-600'>
                {healthLoading ? "Checking..." : health?.status || "Unknown"}
              </span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
