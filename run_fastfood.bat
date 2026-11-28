@echo off
cd /d "%~dp0"
echo SECTION 3 - FAST FOOD
echo.
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run_fastfood.py
) else (
    python run_fastfood.py
)
echo.
pause
