param([int]$Port=8000)
Set-Location $PSScriptRoot
python -m uvicorn fleetforecast.api:app --host 127.0.0.1 --port $Port
