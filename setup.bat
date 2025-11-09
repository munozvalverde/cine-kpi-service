@echo off

echo Setting up Cinema KPI Service...

REM Create virtual environment
py -3.11 -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
pip install -r requirements.txt

REM Copy environment file
if not exist .env (
    copy .env.example .env
    echo Created .env file. Please update with your database credentials.
)

echo Setup complete!
echo To run the service:
echo   venv\Scripts\activate.bat
echo   python -m app.main
echo Or use: run.bat
pause
