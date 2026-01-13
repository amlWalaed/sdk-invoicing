@echo off
echo Starting ERP & POS System...
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Running installation...
    call install.bat
    if errorlevel 1 (
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the application
python main.py

pause

