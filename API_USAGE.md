# FileBuddy API Usage Guide

This document provides detailed information about using the FileBuddy API.

## 🔗 Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://your-domain.com/api`

## 🔐 Authentication

Currently, no authentication is required for Phase 1. Future phases will include API key authentication.

## 📁 File Management Endpoints

### Upload Files

**POST** `/files/upload`

Upload one or more files for processing.

**Request:**

```bash
curl -X POST "http://localhost:8000/files/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@document.pdf" \
  -F "files=@report.txt" \
  -F "priority=5"
```

**Response:**

```json
{
  "message": "Successfully uploaded 2 files",
  "files_processed": 2,
  "files_queued": ["document.pdf", "report.txt"]
}
```

### List Files

**GET** `/files/list`

Get a list of all files with their AI suggestions and version history.

**Parameters:**

- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum records to return (default: 100)
- `status` (string): Filter by status (pending, processing, completed, failed)

**Request:**

```bash
curl "http://localhost:8000/files/list?limit=10&status=completed"
```

**Response:**

```json
[
  {
    "FileID": 1,
    "OriginalName": "document.pdf",
    "CurrentName": "contract_agreement_2024.pdf",
    "Status": "completed",
    "Priority": 0,
    "FileType": "pdf",
    "InputPath": "/app/input/document.pdf",
    "OutputPath": "/app/output/contracts/contract_agreement_2024.pdf",
    "TimestampAdded": "2024-01-15T10:30:00",
    "TimestampProcessed": "2024-01-15T10:31:30",
    "FileSize": 245760,
    "ContentHash": "abc123...",
    "ai_suggestions": [
      {
        "SuggestionID": 1,
        "FileID": 1,
        "SuggestedName": "contract_agreement_2024.pdf",
        "SuggestedPath": "contracts",
        "Tags": "contract, legal, agreement",
        "Summary": "Legal contract agreement document",
        "Applied": true,
        "AppliedAt": "2024-01-15T10:31:30"
      }
    ],
    "versions": [
      {
        "VersionID": 1,
        "FileID": 1,
        "PreviousName": "document.pdf",
        "NewName": "contract_agreement_2024.pdf",
        "ChangeType": "both"
      }
    ]
  }
]
```

### Get File Details

**GET** `/files/{file_id}`

Get detailed information about a specific file.

**Request:**

```bash
curl "http://localhost:8000/files/1"
```

### Trigger Processing

**POST** `/files/process`

Manually trigger file processing.

**Request Body:**

```json
{
  "file_ids": [1, 2, 3], // Optional: specific files
  "priority": 5 // Optional: processing priority
}
```

**Request:**

```bash
curl -X POST "http://localhost:8000/files/process" \
  -H "Content-Type: application/json" \
  -d '{"file_ids": [1, 2], "priority": 5}'
```

### Search Files

**GET** `/files/search`

Search files by name.

**Parameters:**

- `q` (string): Search query
- `limit` (int): Maximum results (default: 50)

**Request:**

```bash
curl "http://localhost:8000/files/search?q=contract&limit=10"
```

## ⚙️ Settings Endpoints

### Toggle Auto-Apply

**POST** `/toggle/auto_apply`

Enable or disable automatic application of AI suggestions.

**Request:**

```bash
curl -X POST "http://localhost:8000/toggle/auto_apply" \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'
```

### Toggle Continuous Monitoring

**POST** `/toggle/continuous_monitor`

Enable or disable continuous folder monitoring.

**Request:**

```bash
curl -X POST "http://localhost:8000/toggle/continuous_monitor" \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'
```

### Set AI Provider

**POST** `/ai/provider`

Set the current AI provider.

**Request:**

```bash
curl -X POST "http://localhost:8000/ai/provider" \
  -H "Content-Type: application/json" \
  -d '{"provider": "openai"}'
```

### Get Settings

**GET** `/settings`

Get all application settings.

**Response:**

```json
[
  {
    "SettingID": 1,
    "SettingKey": "auto_apply_suggestions",
    "SettingValue": "false",
    "Description": "Automatically apply AI suggestions to files",
    "UpdatedAt": "2024-01-15T10:00:00"
  }
]
```

## 📊 System Endpoints

### Health Check

**GET** `/health`

Check system health status.

**Response:**

```json
{
  "status": "healthy",
  "database": "connected",
  "queue": {
    "regular_queue": 5,
    "priority_queue": 2,
    "processing": 1,
    "total_pending": 7
  }
}
```

### Statistics

**GET** `/stats`

Get comprehensive system statistics.

**Response:**

```json
{
  "files": {
    "total_files": 150,
    "pending": 10,
    "processing": 2,
    "completed": 135,
    "failed": 3
  },
  "queue": {
    "regular_queue": 8,
    "priority_queue": 2,
    "processing": 2,
    "total_pending": 10
  }
}
```

### Queue Status

**GET** `/queue/status`

Get current queue status.

**Response:**

```json
{
  "regular_queue": 8,
  "priority_queue": 2,
  "processing": 2,
  "total_pending": 10
}
```

## 🔄 File Processing Workflow

1. **File Upload/Detection**

   - Files uploaded via API or detected in input folder
   - File metadata calculated (size, hash, type)
   - Database record created with "pending" status

2. **Queue Processing**

   - Files added to Redis queue (priority or regular)
   - Worker picks up jobs from queue
   - Status updated to "processing"

3. **AI Analysis**

   - File content extracted (TXT/PDF)
   - Content sent to OpenAI for analysis
   - AI suggestions stored in database

4. **File Organization**

   - If auto-apply enabled, suggestions applied automatically
   - Files moved to organized folder structure
   - Version history recorded

5. **Completion**
   - Status updated to "completed"
   - Processing timestamp recorded
   - Queue job marked as finished

## 🚨 Error Handling

### Common HTTP Status Codes

- **200**: Success
- **400**: Bad Request (invalid parameters)
- **404**: Not Found (file/resource doesn't exist)
- **422**: Validation Error (invalid request body)
- **500**: Internal Server Error

### Error Response Format

```json
{
  "detail": "Error description",
  "type": "error_type"
}
```

## 📝 Examples

### Complete File Upload and Processing

```bash
#!/bin/bash

# 1. Upload files
UPLOAD_RESPONSE=$(curl -s -X POST "http://localhost:8000/files/upload" \
  -F "files=@contract.pdf" \
  -F "priority=5")

echo "Upload response: $UPLOAD_RESPONSE"

# 2. Check queue status
curl -s "http://localhost:8000/queue/status"

# 3. Monitor processing (poll until completed)
while true; do
  STATUS=$(curl -s "http://localhost:8000/files/list?status=processing" | jq length)
  if [ "$STATUS" -eq 0 ]; then
    echo "All files processed"
    break
  fi
  echo "Files still processing: $STATUS"
  sleep 2
done

# 4. Get final results
curl -s "http://localhost:8000/files/list?status=completed" | jq '.[0]'
```

### Batch Processing

```python
import requests
import time

# Upload multiple files
files = [
    ('files', open('document1.pdf', 'rb')),
    ('files', open('document2.txt', 'rb')),
    ('files', open('document3.pdf', 'rb'))
]

response = requests.post(
    'http://localhost:8000/files/upload',
    files=files,
    data={'priority': 3}
)

print(f"Upload result: {response.json()}")

# Monitor processing
while True:
    stats = requests.get('http://localhost:8000/stats').json()

    if stats['files']['processing'] == 0:
        print("All files processed")
        break

    print(f"Processing: {stats['files']['processing']}, Pending: {stats['files']['pending']}")
    time.sleep(2)

# Get results
files = requests.get('http://localhost:8000/files/list?status=completed').json()
for file in files:
    print(f"File: {file['CurrentName']}, Path: {file['OutputPath']}")
```

## 🔧 Integration Examples

### Webhook Integration

```python
# Example webhook handler for external systems
@app.post("/webhook/file_processed")
async def file_processed_webhook(file_id: int):
    # Your custom logic here
    pass
```

### Custom AI Provider

```python
from ai_service import AIProvider

class CustomAIProvider(AIProvider):
    async def analyze_file(self, content: str, filename: str, file_type: str):
        # Your custom AI logic
        return {
            "suggested_name": "custom_name.pdf",
            "suggested_path": "custom/path",
            "tags": "custom, tags",
            "summary": "Custom analysis"
        }
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Redis Documentation](https://redis.io/documentation)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
