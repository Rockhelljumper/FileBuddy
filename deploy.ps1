# FileBuddy Deployment Script for Windows PowerShell

Write-Host "🚀 Starting FileBuddy deployment..." -ForegroundColor Green

# Check if Docker is installed
if (!(Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker is not installed. Please install Docker Desktop first." -ForegroundColor Red
    exit 1
}

if (!(Get-Command docker-compose -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker Compose is not installed. Please install Docker Compose first." -ForegroundColor Red
    exit 1
}

# Check if .env file exists
if (!(Test-Path .env)) {
    Write-Host "⚠️  .env file not found. Creating from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "📝 Please edit .env file with your configuration and run this script again." -ForegroundColor Yellow
    exit 1
}

# Read environment variables
$envContent = Get-Content .env
$envVars = @{}
foreach ($line in $envContent) {
    if ($line -match '^([^#][^=]*?)=(.*)$') {
        $envVars[$matches[1]] = $matches[2]
    }
}

# Validate required environment variables
if (!$envVars.OPENAI_API_KEY -or $envVars.OPENAI_API_KEY -eq "your_openai_api_key_here") {
    Write-Host "❌ OPENAI_API_KEY is not set in .env file" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Environment configuration validated" -ForegroundColor Green

# Create necessary directories
Write-Host "📁 Creating directories..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path input, output, temp, config | Out-Null

# Build and start services
Write-Host "🏗️  Building and starting services..." -ForegroundColor Cyan
docker-compose up -d --build

# Wait for services to be ready
Write-Host "⏳ Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep 10

# Check service health
Write-Host "🔍 Checking service health..." -ForegroundColor Cyan

# Check database
$dbReady = $false
for ($i = 1; $i -le 30; $i++) {
    try {
        $result = docker-compose exec -T mssql /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P $envVars.MSSQL_PASSWORD -Q "SELECT 1" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Database is ready" -ForegroundColor Green
            $dbReady = $true
            break
        }
    }
    catch {}
    Write-Host "⏳ Waiting for database... ($i/30)" -ForegroundColor Yellow
    Start-Sleep 2
}

# Check Redis
$redisReady = $false
for ($i = 1; $i -le 10; $i++) {
    try {
        $result = docker-compose exec -T redis redis-cli ping 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Redis is ready" -ForegroundColor Green
            $redisReady = $true
            break
        }
    }
    catch {}
    Write-Host "⏳ Waiting for Redis... ($i/10)" -ForegroundColor Yellow
    Start-Sleep 1
}

# Check backend API
$backendReady = $false
for ($i = 1; $i -le 20; $i++) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Backend API is ready" -ForegroundColor Green
            $backendReady = $true
            break
        }
    }
    catch {}
    Write-Host "⏳ Waiting for backend API... ($i/20)" -ForegroundColor Yellow
    Start-Sleep 3
}

# Check frontend
$frontendReady = $false
for ($i = 1; $i -le 15; $i++) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:3002" -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Frontend is ready" -ForegroundColor Green
            $frontendReady = $true
            break
        }
    }
    catch {}
    Write-Host "⏳ Waiting for frontend... ($i/15)" -ForegroundColor Yellow
    Start-Sleep 2
}

Write-Host ""
Write-Host "🎉 FileBuddy deployment completed!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Service Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "🔗 Access URLs:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:3002"
Write-Host "   Backend API: http://localhost:8000"
Write-Host "   API Documentation: http://localhost:8000/docs"
Write-Host ""
Write-Host "📝 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Open http://localhost:3002 in your browser"
Write-Host "   2. Upload some test files"
Write-Host "   3. Monitor processing in the web interface"
Write-Host "   4. Check logs: docker-compose logs -f"
Write-Host ""
Write-Host "🛑 To stop: docker-compose down" -ForegroundColor Red
Write-Host "🔄 To restart: docker-compose restart" -ForegroundColor Blue
