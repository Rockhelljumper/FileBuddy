# FileBuddy - AI-Powered File Management System

An automated file management system with async AI-driven file classification, renaming, and organization using MSSQL as the backend database.

## 🚀 Features

- **AI-Driven Classification**: Automatically analyze and categorize files using OpenAI
- **Async Processing**: Queue-based file processing with Redis for scalability
- **Modern Web UI**: React/Next.js frontend with real-time updates
- **Production Database**: MSSQL database with proper schema and relationships
- **File Monitoring**: Automatic detection of new files in input folders
- **Version Tracking**: Complete history of file changes and movements
- **Flexible Configuration**: JSON-based rules and environment configuration

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │    Database     │
│   (Next.js)     │◄──►│   (FastAPI)     │◄──►│    (MSSQL)      │
│   Port: 3000    │    │   Port: 8000    │    │   Port: 1433    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │     Worker      │    │     Redis       │
                       │   (Async)       │◄──►│    (Queue)      │
                       │                 │    │   Port: 6379    │
                       └─────────────────┘    └─────────────────┘
```

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python 3.11+), SQLAlchemy, Redis
- **Frontend**: Next.js, React, TypeScript, Tailwind CSS
- **Database**: Microsoft SQL Server (MSSQL)
- **Queue**: Redis for async job processing
- **AI**: OpenAI API (extensible for other providers)
- **File Processing**: PyPDF2, pdfminer.six for PDF parsing
- **Deployment**: Docker Compose

## 📋 Prerequisites

- Docker and Docker Compose
- OpenAI API key
- At least 4GB RAM for containers

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd FileBuddy
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` file with your settings:

```env
OPENAI_API_KEY=your_openai_api_key_here
INPUT_FOLDER=./input
OUTPUT_FOLDER=./output
MSSQL_PASSWORD=FileBuddy123!
```

### 3. Start Services

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### 4. Access Application

- **Frontend**: http://localhost:3002
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

```
FileBuddy/
├── backend/                 # FastAPI backend
│   ├── main.py             # Main API application
│   ├── worker.py           # Async file processing worker
│   ├── models.py           # Database models
│   ├── schemas.py          # Pydantic schemas
│   ├── database.py         # Database configuration
│   ├── db_service.py       # Database service layer
│   ├── ai_service.py       # AI provider abstraction
│   ├── file_processor.py   # File content extraction
│   ├── queue_service.py    # Redis queue management
│   ├── folder_monitor.py   # Folder monitoring service
│   ├── config.py           # Configuration management
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Backend container
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js app directory
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom React hooks
│   │   ├── lib/           # Utility functions
│   │   └── types/         # TypeScript types
│   ├── package.json       # Node.js dependencies
│   └── Dockerfile         # Frontend container
├── database/              # Database initialization
│   └── init/             # SQL initialization scripts
├── config/               # Configuration files
│   └── folder_rules.json # File organization rules
├── input/                # Input folder for files
├── output/               # Output folder for organized files
├── docker-compose.yml    # Docker services configuration
├── .env.example          # Environment variables template
└── README.md            # This file
```

## 🔧 Configuration

### Environment Variables

| Variable                 | Description                      | Default                  |
| ------------------------ | -------------------------------- | ------------------------ |
| `OPENAI_API_KEY`         | OpenAI API key for file analysis | Required                 |
| `INPUT_FOLDER`           | Path to input folder             | `./input`                |
| `OUTPUT_FOLDER`          | Path to output folder            | `./output`               |
| `MSSQL_PASSWORD`         | Database password                | `FileBuddy123!`          |
| `REDIS_URL`              | Redis connection URL             | `redis://localhost:6379` |
| `AUTO_APPLY_SUGGESTIONS` | Auto-apply AI suggestions        | `false`                  |
| `CONTINUOUS_MONITORING`  | Monitor input folder             | `true`                   |

### Folder Rules

Edit `config/folder_rules.json` to customize:

- Folder structure and categories
- File naming conventions
- AI prompt templates

## 📊 Database Schema

### Tables

- **Files**: Main file records with metadata
- **AISuggestions**: AI analysis results and suggestions
- **Versions**: File change history and versioning
- **Settings**: Application configuration

### Key Relationships

- Files → AISuggestions (1:N)
- Files → Versions (1:N)
- All tables include proper foreign keys and indexes

## 🔄 API Endpoints

### File Management

- `POST /files/upload` - Upload files
- `GET /files/list` - List files with pagination
- `GET /files/{file_id}` - Get file details
- `POST /files/process` - Trigger batch processing
- `GET /files/search` - Search files

### Settings

- `POST /toggle/auto_apply` - Toggle auto-apply
- `POST /toggle/continuous_monitor` - Toggle monitoring
- `POST /ai/provider` - Set AI provider
- `GET /settings` - Get all settings

### System

- `GET /health` - Health check
- `GET /stats` - System statistics
- `GET /queue/status` - Queue status

## 🔍 Usage

### 1. Upload Files

- Drag and drop files into the web interface (http://localhost:3002)
- Or use the API endpoint with multipart form data
- Supported formats: TXT, PDF

### 2. Monitor Processing

- View real-time status in the web interface
- Files are automatically queued for AI analysis
- Priority-based processing (higher priority first)

### 3. Review Suggestions

- AI provides filename and folder suggestions
- View raw AI responses for transparency
- Toggle auto-apply or manually review

### 4. Track Changes

- Complete version history for all file operations
- Audit trail of AI suggestions and applications

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Failed**

   ```bash
   # Check MSSQL container status
   docker-compose logs mssql

   # Restart database
   docker-compose restart mssql
   ```

2. **Redis Connection Issues**

   ```bash
   # Check Redis container
   docker-compose logs redis

   # Clear Redis data
   docker-compose exec redis redis-cli FLUSHALL
   ```

3. **Worker Not Processing**

   ```bash
   # Check worker logs
   docker-compose logs worker

   # Restart worker
   docker-compose restart worker
   ```

4. **OpenAI API Errors**
   - Verify API key in `.env`
   - Check API quota and billing
   - Monitor worker logs for specific errors

### Development Mode

```bash
# Run backend locally
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Run frontend locally (will run on port 3000 in dev mode)
cd frontend
npm install
npm run dev

# Run worker locally
cd backend
python worker.py
```

## 🔒 Security Considerations

- Database uses strong passwords and proper authentication
- API includes CORS configuration for frontend access
- File uploads are validated for type and size
- SQL injection protection through SQLAlchemy ORM
- Environment variables for sensitive configuration

## 📈 Monitoring

- Health check endpoint for service monitoring
- Real-time statistics and queue status
- Comprehensive logging throughout the application
- Database indexes for performance optimization

## 🚧 Phase 1 Limitations

- Single AI provider (OpenAI only)
- Basic file types (TXT, PDF only)
- Simple folder monitoring (no advanced rules)
- Web UI only (no mobile app)

## 🛣️ Roadmap (Phase 2)

- [ ] Local AI integration (Ollama, etc.)
- [ ] Additional file types (DOCX, images)
- [ ] Advanced folder rules and automation
- [ ] Mobile application
- [ ] Bulk operations and batch management
- [ ] Advanced search and filtering
- [ ] File content indexing and full-text search
- [ ] Integration with cloud storage providers

## 📄 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:

- Check the troubleshooting section
- Review container logs
- Create an issue in the repository
