-- Create the Filebuddy database
USE master;
GO

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'Filebuddy')
BEGIN
    CREATE DATABASE Filebuddy;
END
GO

USE Filebuddy;
GO
