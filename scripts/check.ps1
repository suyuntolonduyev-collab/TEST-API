# Запускает все проверки проекта. Задача готова, только если скрипт проходит.
Set-Location -Path (Join-Path $PSScriptRoot "..")

$python = ".\venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "venv not found. Create it: python -m venv venv" -ForegroundColor Red
    exit 1
}

Write-Host "== pytest ==" -ForegroundColor Cyan
& $python -m pytest -q
$code = $LASTEXITCODE

if ($code -eq 5) {
    Write-Host "No tests collected yet: treated as OK" -ForegroundColor Yellow
} elseif ($code -ne 0) {
    Write-Host "Tests FAILED (exit code $code)" -ForegroundColor Red
    exit $code
}

Write-Host "All checks passed" -ForegroundColor Green
exit 0