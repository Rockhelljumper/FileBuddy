# FileBuddy Timezone Fix Test Script
Write-Host "🧪 FileBuddy Timezone Fix Verification" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""

# Test 1: Check if frontend is accessible
Write-Host "1. Testing Frontend Accessibility..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3002" -TimeoutSec 5
    Write-Host "   ✅ Frontend is accessible (Status: $($response.StatusCode))" -ForegroundColor Green
}
catch {
    Write-Host "   ❌ Frontend not accessible: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test 2: Check API response format
Write-Host "2. Testing API Timestamp Format..." -ForegroundColor Yellow
try {
    $files = Invoke-RestMethod -Uri "http://localhost:8000/files/list?skip=0&limit=1" -Method GET
    if ($files.Count -gt 0) {
        $timestamp = $files[0].TimestampAdded
        Write-Host "   ✅ API Timestamp: $timestamp" -ForegroundColor Green
        
        # Verify format
        if ($timestamp -match '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+$') {
            Write-Host "   ✅ Timestamp format is correct (UTC without Z)" -ForegroundColor Green
        }
        else {
            Write-Host "   ⚠️  Unexpected timestamp format" -ForegroundColor Yellow
        }
    }
    else {
        Write-Host "   ⚠️  No files found in database" -ForegroundColor Yellow
    }
}
catch {
    Write-Host "   ❌ API test failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: Run Playwright tests
Write-Host "3. Running Playwright Tests..." -ForegroundColor Yellow
try {
    Set-Location tests
    $testResult = & npx playwright test timezone.spec.js --reporter=line 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   ✅ All Playwright tests passed!" -ForegroundColor Green
    }
    else {
        Write-Host "   ❌ Some Playwright tests failed:" -ForegroundColor Red
        Write-Host "   $testResult" -ForegroundColor Red
    }
    Set-Location ..
}
catch {
    Write-Host "   ❌ Failed to run Playwright tests: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "🎯 Manual Verification Steps:" -ForegroundColor Cyan
Write-Host "1. Visit: http://localhost:3002" -ForegroundColor White
Write-Host "2. Hard refresh (Ctrl+F5) to clear cache" -ForegroundColor White
Write-Host "3. Check 'ADDED' column - should show 'X minutes ago' not 'in about X hours'" -ForegroundColor White
Write-Host "4. Visit: http://localhost:3002/debug for detailed timezone info" -ForegroundColor White
Write-Host ""
Write-Host "✨ Expected Result: Timestamps should show correct local time!" -ForegroundColor Green
