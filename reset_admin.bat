@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ===== AURA - Admin account recovery =====
if exist "AuraClinic.exe" (
  start "" "AuraClinic.exe" --reset-admin
  exit /b 0
)
set PY=python
where python >nul 2>nul || set PY=py -3
%PY% main.py --reset-admin
if errorlevel 1 (
  echo.
  echo The graphical window failed. Switching to text mode...
  echo.
  %PY% reset_admin_cli.py
)
pause
