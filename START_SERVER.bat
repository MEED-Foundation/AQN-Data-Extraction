@echo off
echo ========================================
echo   AQN Data Processing Tool
echo ========================================
echo.
echo Starting Flask server...
echo The debugger will show all output here.
echo.
echo Press Ctrl+C to stop the server.
echo.
cd /d "%~dp0"
python app.py
pause

