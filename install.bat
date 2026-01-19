@echo off
echo ================================================
echo  Installing Dependencies for Arbitrage Bot
echo ================================================
echo.

cd /d "%~dp0"

echo Installing Python packages...
pip install -r requirements.txt

echo.
echo ================================================
echo  Installation Complete!
echo ================================================
echo.
echo To start the bot, run: start_bot.bat
echo.
pause
