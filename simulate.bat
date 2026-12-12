@echo off
title PayOrbit Live Data Simulator & Storyteller
cls
color 0b
echo =======================================================================
echo          PAYORBIT REAL-TIME LIVE DATA SIMULATOR ^& STORYTELLER
echo             Continuous Billing ^& Revenue Event Stream
echo =======================================================================
echo.
echo Tip: Keep your browser open at http://127.0.0.1:5000/dashboard
echo As events run here, watch the web dashboard numbers update live!
echo.
set PY_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
where python >nul 2>nul
if %ERRORLEVEL% equ 0 set PY_CMD=python

%PY_CMD% live_simulator.py
pause
