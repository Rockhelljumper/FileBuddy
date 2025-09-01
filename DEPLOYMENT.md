# FileBuddy Deployment Guide

This guide covers deploying FileBuddy in different environments.

## 🐳 Docker Deployment (Recommended)

### Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- 4GB+ RAM
- 10GB+ disk space

### Production Deployment

1. **Clone Repository**

   ```bash
   git clone <repository-url>
   cd FileBuddy
   ```

2. **Environment Configuration**

   ```bash
   cp .env.example .env
   # Edit .env with your production values
   ```

3. **Production Environment Variables**

   ```env
   # Required
   OPENAI_API_KEY=your_production_openai_key

   # Database (use strong passwords)
   MSSQL_PASSWORD=YourStrongPassword123!

   # Paths (use absolute paths in production)
   INPUT_FOLDER=/data/filebuddy/input
   OUTPUT_FOLDER=/data/filebuddy/output

   # Optional optimizations
   MAX_WORKERS=8
   QUEUE_TIMEOUT=600
   ```

4. **Create Data Directories**

   ```bash
   sudo mkdir -p /data/filebuddy/{input,output,temp}
   sudo chown -R $USER:$USER /data/filebuddy
   ```

5. **Start Services**

   ```bash
   # Production mode
   docker-compose -f docker-compose.yml up -d

   # Check status
   docker-compose ps
   docker-compose logs -f
   ```

6. **Verify Deployment**

   ```bash
   # Health check
   curl http://localhost:8000/health

   # Frontend access
   curl http://localhost:3000
   ```

### Production Optimizations

1. **Database Performance**

   ```yaml
   # Add to docker-compose.yml mssql service
   environment:
     - MSSQL_MEMORY_LIMIT_MB=2048
     - MSSQL_MAX_CONNECTIONS=100
   ```

2. **Redis Persistence**

   ```yaml
   # Add to docker-compose.yml redis service
   command: redis-server --appendonly yes --maxmemory 512mb
   ```

3. **Worker Scaling**
   ```yaml
   # Scale workers
   docker-compose up -d --scale worker=4
   ```

## 🖥️ Local Development

### Backend Development

1. **Setup Python Environment**

   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate     # Windows

   pip install -r requirements.txt
   ```

2. **Database Setup**

   ```bash
   # Start only database and Redis
   docker-compose up -d mssql redis
   ```

3. **Run Backend**

   ```bash
   # Set environment variables
   export OPENAI_API_KEY=your_key
   export MSSQL_SERVER=localhost

   # Start API server
   uvicorn main:app --reload --host 0.0.0.0 --port 8000

   # Start worker (separate terminal)
   python worker.py
   ```

### Frontend Development

1. **Setup Node.js Environment**

   ```bash
   cd frontend
   npm install
   ```

2. **Environment Configuration**

   ```bash
   # Create .env.local
   echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
   ```

3. **Run Frontend**
   ```bash
   npm run dev
   ```

## ☁️ Cloud Deployment

### AWS Deployment

1. **EC2 Instance**

   - Minimum: t3.medium (2 vCPU, 4GB RAM)
   - Storage: 20GB+ EBS volume
   - Security Group: Ports 80, 443, 22

2. **RDS for Database**

   ```bash
   # Use AWS RDS SQL Server instead of container
   # Update MSSQL_SERVER in .env to RDS endpoint
   ```

3. **ElastiCache for Redis**

   ```bash
   # Use AWS ElastiCache Redis cluster
   # Update REDIS_URL in .env to ElastiCache endpoint
   ```

4. **Application Load Balancer**
   ```bash
   # Configure ALB for frontend (port 3000)
   # Configure ALB for backend API (port 8000)
   ```

### Azure Deployment

1. **Container Instances**

   ```yaml
   # Use Azure Container Instances
   # Deploy via docker-compose with ACI context
   ```

2. **Azure SQL Database**

   ```bash
   # Use Azure SQL Database
   # Update connection string accordingly
   ```

3. **Azure Cache for Redis**
   ```bash
   # Use managed Redis service
   ```

## 🔧 Configuration Management

### Database Configuration

1. **Connection Pooling**

   ```python
   # In database.py, adjust pool settings
   engine = create_engine(
       database_url,
       pool_size=20,
       max_overflow=30,
       pool_timeout=30
   )
   ```

2. **Performance Tuning**
   ```sql
   -- Add custom indexes
   CREATE INDEX IX_Files_ContentHash ON Files(ContentHash);
   CREATE INDEX IX_Files_FileType_Status ON Files(FileType, Status);
   ```

### Redis Configuration

1. **Memory Optimization**

   ```bash
   # In docker-compose.yml
   command: redis-server --maxmemory 1gb --maxmemory-policy allkeys-lru
   ```

2. **Persistence**
   ```bash
   # Enable RDB snapshots
   command: redis-server --save 900 1 --save 300 10
   ```

## 📊 Monitoring and Maintenance

### Health Monitoring

1. **Service Health Checks**

   ```bash
   # Check all services
   curl http://localhost:8000/health

   # Check specific components
   curl http://localhost:8000/stats
   curl http://localhost:8000/queue/status
   ```

2. **Database Monitoring**

   ```sql
   -- Check database size
   SELECT
       DB_NAME() as DatabaseName,
       SUM(size) * 8 / 1024 as SizeMB
   FROM sys.database_files;

   -- Check table row counts
   SELECT
       t.name as TableName,
       p.rows as RowCount
   FROM sys.tables t
   JOIN sys.partitions p ON t.object_id = p.object_id
   WHERE p.index_id IN (0,1);
   ```

### Log Management

1. **Container Logs**

   ```bash
   # View logs
   docker-compose logs -f backend
   docker-compose logs -f worker
   docker-compose logs -f frontend

   # Log rotation (add to docker-compose.yml)
   logging:
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```

2. **Application Logs**

   ```python
   # Configure structured logging
   import structlog

   structlog.configure(
       processors=[
           structlog.processors.JSONRenderer()
       ]
   )
   ```

### Backup and Recovery

1. **Database Backup**

   ```bash
   # Create backup
   docker-compose exec mssql /opt/mssql-tools/bin/sqlcmd \
     -S localhost -U sa -P FileBuddy123! \
     -Q "BACKUP DATABASE Filebuddy TO DISK = '/var/opt/mssql/backup/filebuddy.bak'"

   # Restore backup
   docker-compose exec mssql /opt/mssql-tools/bin/sqlcmd \
     -S localhost -U sa -P FileBuddy123! \
     -Q "RESTORE DATABASE Filebuddy FROM DISK = '/var/opt/mssql/backup/filebuddy.bak'"
   ```

2. **File Backup**
   ```bash
   # Backup processed files
   tar -czf filebuddy-files-$(date +%Y%m%d).tar.gz input/ output/
   ```

## 🔐 Security

### Production Security Checklist

- [ ] Change default database passwords
- [ ] Use environment variables for all secrets
- [ ] Enable HTTPS with SSL certificates
- [ ] Configure firewall rules
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Backup encryption

### Network Security

1. **Reverse Proxy Setup**
   ```nginx
   # Nginx configuration
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:3000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }

       location /api/ {
           proxy_pass http://localhost:8000/;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

## 🚨 Troubleshooting

### Common Issues

1. **"Database connection failed"**

   - Check MSSQL container status
   - Verify credentials in .env
   - Ensure database is fully initialized

2. **"Queue service unavailable"**

   - Check Redis container status
   - Verify Redis URL configuration
   - Clear Redis data if corrupted

3. **"Worker not processing files"**

   - Check worker container logs
   - Verify OpenAI API key
   - Check queue status

4. **"Frontend can't reach backend"**
   - Verify NEXT_PUBLIC_API_URL
   - Check CORS configuration
   - Ensure backend is running

### Debug Commands

```bash
# Check container status
docker-compose ps

# View specific service logs
docker-compose logs -f [service-name]

# Execute commands in containers
docker-compose exec backend bash
docker-compose exec mssql /bin/bash

# Reset everything
docker-compose down -v
docker-compose up -d

# Database shell access
docker-compose exec mssql /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P FileBuddy123!
```

## 📞 Support

For deployment issues:

1. Check container logs first
2. Verify environment configuration
3. Review network connectivity
4. Check resource utilization
5. Create issue with logs and configuration details
