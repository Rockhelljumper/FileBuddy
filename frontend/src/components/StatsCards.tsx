"use client";

import { useStats } from "@/hooks/useStats";
import {
  FileText,
  Clock,
  CheckCircle,
  AlertCircle,
  Loader,
} from "lucide-react";

export function StatsCards() {
  const { data: stats, isLoading, error } = useStats();

  if (isLoading) {
    return (
      <div className='grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6'>
        {[...Array(5)].map((_, i) => (
          <div key={i} className='card p-6 animate-pulse'>
            <div className='h-4 bg-gray-200 rounded w-3/4 mb-2'></div>
            <div className='h-8 bg-gray-200 rounded w-1/2'></div>
          </div>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className='card p-6'>
        <div className='flex items-center space-x-2 text-red-600'>
          <AlertCircle className='w-5 h-5' />
          <span>Failed to load statistics</span>
        </div>
      </div>
    );
  }

  const fileStats = stats?.files || {
    total_files: 0,
    pending: 0,
    processing: 0,
    completed: 0,
    failed: 0,
  };
  const queueStats = stats?.queue || {
    regular_queue: 0,
    priority_queue: 0,
    processing: 0,
    total_pending: 0,
  };

  const cards = [
    {
      title: "Total Files",
      value: fileStats.total_files || 0,
      icon: FileText,
      color: "text-blue-600",
      bgColor: "bg-blue-50",
    },
    {
      title: "Pending",
      value: fileStats.pending || 0,
      icon: Clock,
      color: "text-yellow-600",
      bgColor: "bg-yellow-50",
    },
    {
      title: "Processing",
      value: fileStats.processing || 0,
      icon: Loader,
      color: "text-blue-600",
      bgColor: "bg-blue-50",
    },
    {
      title: "Completed",
      value: fileStats.completed || 0,
      icon: CheckCircle,
      color: "text-green-600",
      bgColor: "bg-green-50",
    },
    {
      title: "Queue Size",
      value: queueStats.total_pending || 0,
      icon: Clock,
      color: "text-purple-600",
      bgColor: "bg-purple-50",
    },
  ];

  return (
    <div className='grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6'>
      {cards.map((card, index) => {
        const Icon = card.icon;
        return (
          <div key={index} className='card p-6'>
            <div className='flex items-center justify-between'>
              <div>
                <p className='text-sm font-medium text-gray-600'>
                  {card.title}
                </p>
                <p className='text-2xl font-bold text-gray-900'>{card.value}</p>
              </div>
              <div className={`p-3 rounded-full ${card.bgColor}`}>
                <Icon className={`w-6 h-6 ${card.color}`} />
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
