# PowerShell script to test the TTS API
# Run this after starting the API server with: python api_server.py

Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "Testing Bilingual TTS API" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:7860"

# Test 1: Health Check
Write-Host "Test 1: Health Check" -ForegroundColor Yellow
Write-Host "GET $baseUrl/health" -ForegroundColor Gray
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host "✅ SUCCESS" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 2: Get Speakers
Write-Host "Test 2: Get Available Speakers" -ForegroundColor Yellow
Write-Host "GET $baseUrl/speakers" -ForegroundColor Gray
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/speakers" -Method Get
    Write-Host "✅ SUCCESS" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 3: Get Domains
Write-Host "Test 3: Get Available Domains" -ForegroundColor Yellow
Write-Host "GET $baseUrl/domains" -ForegroundColor Gray
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/domains" -Method Get
    Write-Host "✅ SUCCESS" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 4: Synthesize English Speech
Write-Host "Test 4: Synthesize English Speech" -ForegroundColor Yellow
Write-Host "POST $baseUrl/synthesize" -ForegroundColor Gray
$body = @{
    text = "Hello world, this is a test of the English text-to-speech system."
    language = "english"
    speaker_id = 0
    domain_id = 0
    speed = 1.0
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/synthesize" -Method Post -ContentType "application/json" -Body $body
    Write-Host "✅ SUCCESS" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 5: Synthesize Gujarati Speech
Write-Host "Test 5: Synthesize Gujarati Speech" -ForegroundColor Yellow
Write-Host "POST $baseUrl/synthesize" -ForegroundColor Gray
$body = @{
    text = "નમસ્તે, આ ગુજરાતી ટેક્સ્ટ-ટુ-સ્પીચ સિસ્ટમનું પરીક્ષણ છે."
    language = "gujarati"
    speaker_id = 0
    domain_id = 0
    speed = 1.0
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/synthesize" -Method Post -ContentType "application/json" -Body $body
    Write-Host "✅ SUCCESS" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 6: Test with Different Domain (Agriculture)
Write-Host "Test 6: Synthesize with Agriculture Domain" -ForegroundColor Yellow
Write-Host "POST $baseUrl/synthesize" -ForegroundColor Gray
$body = @{
    text = "Farmers are using modern technology to increase crop yields."
    language = "english"
    speaker_id = 0
    domain_id = 0
    speed = 1.0
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/synthesize" -Method Post -ContentType "application/json" -Body $body
    Write-Host "✅ SUCCESS" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 7: Test Error Handling (Empty Text)
Write-Host "Test 7: Error Handling - Empty Text" -ForegroundColor Yellow
Write-Host "POST $baseUrl/synthesize" -ForegroundColor Gray
$body = @{
    text = ""
    language = "english"
    speaker_id = 0
    domain_id = 0
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/synthesize" -Method Post -ContentType "application/json" -Body $body
    Write-Host "❌ UNEXPECTED SUCCESS (should have failed)" -ForegroundColor Red
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "✅ CORRECTLY REJECTED EMPTY TEXT" -ForegroundColor Green
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Gray
}
Write-Host ""

# Test 8: Test Error Handling (Invalid Language)
Write-Host "Test 8: Error Handling - Invalid Language" -ForegroundColor Yellow
Write-Host "POST $baseUrl/synthesize" -ForegroundColor Gray
$body = @{
    text = "Testing invalid language"
    language = "french"
    speaker_id = 0
    domain_id = 0
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/synthesize" -Method Post -ContentType "application/json" -Body $body
    Write-Host "❌ UNEXPECTED SUCCESS (should have failed)" -ForegroundColor Red
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "✅ CORRECTLY REJECTED INVALID LANGUAGE" -ForegroundColor Green
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Gray
}
Write-Host ""

Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "API Testing Complete!" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "For interactive testing, open: http://localhost:7860/docs" -ForegroundColor Yellow
Write-Host ""
