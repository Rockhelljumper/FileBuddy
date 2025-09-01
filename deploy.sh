#!/bin/bash

# FileBuddy Deployment Script
set -e

echo "🚀 Starting FileBuddy deployment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your configuration and run this script again."
    exit 1
fi

# Source environment variables
source .env

# Validate required environment variables
if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_openai_api_key_here" ]; then
    echo "❌ OPENAI_API_KEY is not set in .env file"
    exit 1
fi

echo "✅ Environment configuration validated"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p input output temp config

# Set permissions
chmod 755 input output temp config

# Pull latest images (if any)
echo "📥 Pulling Docker images..."
docker-compose pull

# Build and start services
echo "🏗️  Building and starting services..."
docker-compose up -d --build

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check database
for i in {1..30}; do
    if docker-compose exec -T mssql /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P "$MSSQL_PASSWORD" -Q "SELECT 1" &> /dev/null; then
        echo "✅ Database is ready"
        break
    fi
    echo "⏳ Waiting for database... ($i/30)"
    sleep 2
done

# Check Redis
for i in {1..10}; do
    if docker-compose exec -T redis redis-cli ping &> /dev/null; then
        echo "✅ Redis is ready"
        break
    fi
    echo "⏳ Waiting for Redis... ($i/10)"
    sleep 1
done

# Check backend API
for i in {1..20}; do
    if curl -s http://localhost:8000/health &> /dev/null; then
        echo "✅ Backend API is ready"
        break
    fi
    echo "⏳ Waiting for backend API... ($i/20)"
    sleep 3
done

# Check frontend
for i in {1..15}; do
    if curl -s http://localhost:3002 &> /dev/null; then
        echo "✅ Frontend is ready"
        break
    fi
    echo "⏳ Waiting for frontend... ($i/15)"
    sleep 2
done

echo ""
echo "🎉 FileBuddy deployment completed!"
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🔗 Access URLs:"
echo "   Frontend: http://localhost:3002"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "📝 Next Steps:"
echo "   1. Open http://localhost:3002 in your browser"
echo "   2. Upload some test files"
echo "   3. Monitor processing in the web interface"
echo "   4. Check logs: docker-compose logs -f"
echo ""
echo "🛑 To stop: docker-compose down"
echo "🔄 To restart: docker-compose restart"
