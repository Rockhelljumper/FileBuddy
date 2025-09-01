export interface FileRecord {
  FileID: number;
  OriginalName: string;
  CurrentName: string;
  Status: "pending" | "processing" | "completed" | "failed";
  Priority: number;
  FileType: string;
  InputPath: string;
  OutputPath?: string;
  TimestampAdded: string;
  TimestampProcessed?: string;
  FileSize?: number;
  ContentHash?: string;
  CreatedAt: string;
  UpdatedAt: string;
}

export interface AISuggestion {
  SuggestionID: number;
  FileID: number;
  SuggestedName?: string;
  SuggestedPath?: string;
  Tags?: string;
  Summary?: string;
  RawResponse?: string;
  Timestamp: string;
  Applied: boolean;
  AppliedAt?: string;
}

export interface Version {
  VersionID: number;
  FileID: number;
  PreviousName?: string;
  PreviousPath?: string;
  NewName?: string;
  NewPath?: string;
  ChangeType: "rename" | "move" | "both";
  Timestamp: string;
}

export interface FileWithSuggestions extends FileRecord {
  ai_suggestions: AISuggestion[];
  versions: Version[];
}

export interface Setting {
  SettingID: number;
  SettingKey: string;
  SettingValue: string;
  Description?: string;
  UpdatedAt: string;
}

export interface QueueStatus {
  regular_queue: number;
  priority_queue: number;
  processing: number;
  total_pending: number;
}

export interface FileStats {
  total_files: number;
  pending: number;
  processing: number;
  completed: number;
  failed: number;
}

export interface AppStats {
  files: FileStats;
  queue: QueueStatus;
}

export interface UploadResponse {
  message: string;
  files_processed: number;
  files_queued: string[];
}
