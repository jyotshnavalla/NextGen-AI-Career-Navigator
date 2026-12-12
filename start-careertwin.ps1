$frontendDir = "C:\Users\DELL\CareerTwin-Workspace\app"
$backendDir = "C:\Users\DELL\CareerTwin-Workspace\backend"

$env:Path = "C:\Program Files\nodejs;" + $env:Path

Write-Host "Starting CareerTwin AI frontend and backend..."

$frontendProcess = Start-Process -FilePath "C:\Program Files\nodejs\npm.cmd" -ArgumentList "run dev -- --host 0.0.0.0" -WorkingDirectory $frontendDir -PassThru
$backendProcess = Start-Process -FilePath "$backendDir\.venv\Scripts\python.exe" -ArgumentList "-m uvicorn app.main:app --host 0.0.0.0 --port 8000" -WorkingDirectory $backendDir -PassThru

Write-Host "Frontend PID: $($frontendProcess.Id)"
Write-Host "Backend PID: $($backendProcess.Id)"
Write-Host "Frontend: http://localhost:5174"
Write-Host "Backend: http://127.0.0.1:8000"
Write-Host "Swagger docs: http://127.0.0.1:8000/docs"
