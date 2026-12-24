@echo off
REM =========================================
REM Smart Liquor Shop Server Starter Script
REM =========================================

REM 1️⃣ Activate virtual environment
call venv\Scripts\activate

REM 2️⃣ Install requirements (optional, will skip if already installed)
echo Installing dependencies...
pip install -r requirements.txt

REM 3️⃣ Load environment variables from .env
FOR /F "usebackq tokens=1,2 delims==" %%A IN (.env) DO (
    set %%A=%%B
)

REM 4️⃣ Start Flask server accessible on Wi-Fi
echo Starting Flask server...
python run.py

pause
