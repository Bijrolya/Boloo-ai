@echo off
REM Go to script directory
cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start FastAPI backend
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload

pause