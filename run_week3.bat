@echo off
REM Week 3 package launcher
REM 1. Checks that Python is installed and that the libraries are available.
REM 2. Rebuilds the sizing, geometry, data and report.
REM 3. Opens the Week 3 software (week3.html) in your browser, the report, and the 3D model folder.

cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel%==0 (set PY=python) else (
  where py >nul 2>nul
  if %errorlevel%==0 (set PY=py) else (
    echo Python 3 was not found. Install it from https://www.python.org and tick "Add Python to PATH".
    pause
    exit /b 1
  )
)

echo Checking required libraries (numpy, matplotlib, python-docx)...
%PY% -c "import numpy, matplotlib, docx" >nul 2>nul
if not %errorlevel%==0 (
  echo Installing missing libraries...
  %PY% -m pip install --quiet numpy matplotlib python-docx
  if not %errorlevel%==0 (
    echo Could not install the libraries. Check your internet connection and try again.
    pause
    exit /b 1
  )
)

echo.
echo ============================================================
echo  Rebuilding the Week 3 package...
echo ============================================================
%PY% run_week3.py
if not %errorlevel%==0 (
  echo The rebuild stopped with an error. Read the message above.
  pause
  exit /b 1
)

echo.
echo Opening the software, the report and the 3D model folder...
start "" "%~dp0week3.html"
start "" "%~dp0Week3_Component_Sizing_Report.docx"
start "" "%~dp0cad"

echo.
pause
