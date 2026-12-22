@echo off
setlocal
cd /d "%~dp0.."
if exist ".venv\Scripts\python.exe" set "PATH=%CD%\.venv\Scripts;%PATH%"
if not exist ".venv\Scripts\python.exe" if exist ".build-deps\pptx" set "PYTHONPATH=%CD%\.build-deps"
powershell.exe -NoProfile -File ".\scripts\export.ps1" -KeepSlides
if errorlevel 1 (
 echo Export failed. Check README.md and close Final.pptx and Final.mp4.
 pause
 exit /b 1
)
echo Updated deliverables\Final.mp4 using deliverables\Final.pptx
pause
