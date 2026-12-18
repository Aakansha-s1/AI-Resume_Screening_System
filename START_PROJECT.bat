@echo off
cd /d "%~dp0"
echo ==============================================
echo       AI RESUME SCREENING SYSTEM
echo ==============================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher 'py' was not found. Install Python 3.10+ and enable Add Python to PATH.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 goto error
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
if errorlevel 1 goto error
python -m pip install -r requirements.txt
if errorlevel 1 goto error
echo.
echo Open http://127.0.0.1:5000 in your browser.
echo Keep this window open while using the application.
python app.py
goto end
:error
echo.
echo Setup failed. Read the error above and check your Python installation/internet connection.
:end
pause
