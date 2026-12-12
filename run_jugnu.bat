@echo off
title Jugnu - Smart Evacuation Route Planner
cd /d "%~dp0"

echo.
echo  Jugnu: checking what is needed (first time can take a few minutes)...
echo.
py -m pip install --default-timeout=300 --retries 10 -r requirements.txt
if errorlevel 1 (
    echo.
    echo  Install did not finish. Check your internet and double-click this file again.
    echo  It continues from where it stopped.
    pause
    exit /b
)

echo.
echo  Starting Jugnu... your browser will open by itself.
echo  To stop the app, close this window.
echo.
py -m streamlit run app.py
pause
