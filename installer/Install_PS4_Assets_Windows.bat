@echo off
setlocal
cd /d "%~dp0"
echo Alternate English Dub Restoration - PS4 Asset Installer
echo.
if not exist "%~dp0install_assets.py" (
  echo ERROR: install_assets.py must be in the same folder as this launcher.
  pause
  exit /b 1
)
if not exist "%~dp0assets_manifest.json" (
  echo ERROR: assets_manifest.json must be in the same folder as this launcher.
  pause
  exit /b 1
)
where py >nul 2>&1
if not errorlevel 1 (
  py -3 "%~dp0install_assets.py"
) else (
  where python >nul 2>&1
  if errorlevel 1 (
    echo ERROR: Python 3 is required. Install Python 3 and enable PATH or the Python launcher.
    pause
    exit /b 1
  )
  python "%~dp0install_assets.py"
)
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Installer exited with error code %RESULT%.
pause
exit /b %RESULT%
