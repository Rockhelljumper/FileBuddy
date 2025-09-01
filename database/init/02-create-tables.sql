-- Create tables for Filebuddy application
USE Filebuddy;
GO

-- Files table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Files' AND xtype='U')
BEGIN
    CREATE TABLE Files (
        FileID INT IDENTITY(1,1) PRIMARY KEY,
        OriginalName NVARCHAR(255) NOT NULL,
        CurrentName NVARCHAR(255) NOT NULL,
        Status NVARCHAR(50) NOT NULL DEFAULT 'pending',
        Priority INT NOT NULL DEFAULT 0,
        FileType NVARCHAR(50) NOT NULL,
        InputPath NVARCHAR(500) NOT NULL,
        OutputPath NVARCHAR(500) NULL,
        TimestampAdded DATETIME2 NOT NULL DEFAULT GETDATE(),
        TimestampProcessed DATETIME2 NULL,
        FileSize BIGINT NULL,
        ContentHash NVARCHAR(64) NULL,
        CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
        UpdatedAt DATETIME2 NOT NULL DEFAULT GETDATE()
    );
END
GO

-- AISuggestions table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='AISuggestions' AND xtype='U')
BEGIN
    CREATE TABLE AISuggestions (
        SuggestionID INT IDENTITY(1,1) PRIMARY KEY,
        FileID INT NOT NULL,
        SuggestedName NVARCHAR(255) NULL,
        SuggestedPath NVARCHAR(500) NULL,
        Tags NVARCHAR(1000) NULL,
        Summary NVARCHAR(MAX) NULL,
        RawResponse NVARCHAR(MAX) NULL,
        Timestamp DATETIME2 NOT NULL DEFAULT GETDATE(),
        Applied BIT NOT NULL DEFAULT 0,
        AppliedAt DATETIME2 NULL,
        FOREIGN KEY (FileID) REFERENCES Files(FileID) ON DELETE CASCADE
    );
END
GO

-- Versions table
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Versions' AND xtype='U')
BEGIN
    CREATE TABLE Versions (
        VersionID INT IDENTITY(1,1) PRIMARY KEY,
        FileID INT NOT NULL,
        PreviousName NVARCHAR(255) NULL,
        PreviousPath NVARCHAR(500) NULL,
        NewName NVARCHAR(255) NULL,
        NewPath NVARCHAR(500) NULL,
        ChangeType NVARCHAR(50) NOT NULL, -- 'rename', 'move', 'both'
        Timestamp DATETIME2 NOT NULL DEFAULT GETDATE(),
        FOREIGN KEY (FileID) REFERENCES Files(FileID) ON DELETE CASCADE
    );
END
GO

-- Settings table for application configuration
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Settings' AND xtype='U')
BEGIN
    CREATE TABLE Settings (
        SettingID INT IDENTITY(1,1) PRIMARY KEY,
        SettingKey NVARCHAR(100) NOT NULL UNIQUE,
        SettingValue NVARCHAR(1000) NOT NULL,
        Description NVARCHAR(500) NULL,
        UpdatedAt DATETIME2 NOT NULL DEFAULT GETDATE()
    );
END
GO

-- Insert default settings
IF NOT EXISTS (SELECT * FROM Settings WHERE SettingKey = 'auto_apply_suggestions')
BEGIN
    INSERT INTO Settings (SettingKey, SettingValue, Description)
    VALUES ('auto_apply_suggestions', 'false', 'Automatically apply AI suggestions to files');
END
GO

IF NOT EXISTS (SELECT * FROM Settings WHERE SettingKey = 'continuous_monitoring')
BEGIN
    INSERT INTO Settings (SettingKey, SettingValue, Description)
    VALUES ('continuous_monitoring', 'true', 'Continuously monitor input folder for new files');
END
GO

IF NOT EXISTS (SELECT * FROM Settings WHERE SettingKey = 'ai_provider')
BEGIN
    INSERT INTO Settings (SettingKey, SettingValue, Description)
    VALUES ('ai_provider', 'openai', 'Current AI provider for file processing');
END
GO

-- Create indexes for better performance
CREATE NONCLUSTERED INDEX IX_Files_Status ON Files(Status);
CREATE NONCLUSTERED INDEX IX_Files_Priority ON Files(Priority DESC);
CREATE NONCLUSTERED INDEX IX_Files_TimestampAdded ON Files(TimestampAdded);
CREATE NONCLUSTERED INDEX IX_AISuggestions_FileID ON AISuggestions(FileID);
CREATE NONCLUSTERED INDEX IX_Versions_FileID ON Versions(FileID);
GO
