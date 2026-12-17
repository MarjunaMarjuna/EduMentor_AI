@echo off
title EduMentor AI - Academic Neural Interface
cd /d "%~dp0"
echo ===================================================
echo   EDUMENTOR // AI - Academic Neural Interface
echo ===================================================
echo   Local URL:    http://localhost:8501
echo   Network URL:  http://127.0.0.1:8501
echo ===================================================
echo Starting Streamlit server...
".venv\Scripts\streamlit.exe" run app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
pause
