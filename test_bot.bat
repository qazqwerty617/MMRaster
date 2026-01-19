@echo off
echo ================================================
echo  Testing Arbitrage Bot (Quick Test)
echo ================================================
echo.

cd /d "%~dp0"

echo Starting bot in test mode...
echo The bot will run for 30 seconds then stop
echo Check the output for symbol matching and spread detection
echo.
echo Press Ctrl+C at any time to stop early
echo.

timeout /t 3 /nobreak

python main.py

pause
