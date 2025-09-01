-- Wait for SQL Server to be ready
-- This script ensures the server is ready before running other scripts

DECLARE @timeout INT = 300; -- 5 minutes timeout
DECLARE @start_time DATETIME = GETDATE();

WHILE DATEDIFF(SECOND, @start_time, GETDATE()) < @timeout
BEGIN
    BEGIN TRY
        -- Try to connect and run a simple query
        SELECT @@VERSION;
        BREAK; -- Exit loop if successful
    END TRY
    BEGIN CATCH
        -- Wait 1 second before retrying
        WAITFOR DELAY '00:00:01';
    END CATCH
END

PRINT 'SQL Server is ready for connections';
