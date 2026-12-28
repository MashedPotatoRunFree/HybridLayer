@echo off
title Hybrid Layer Demo Server
cd /d "%~dp0"
REM Kill any existing Flask on port 5000
netstat -ano | findstr ":5000" | For /F %%a in ('tokens*') do @(delims=* percent2=%%a) & if exist %%a (taskkill /F /PID %%a 2>nul)
REM Start Flask app
python simple_app.py
pause
