@echo off
cd /d "%~dp0"
echo Opening in your browser. Keep this window open. Close it to quit.
.venv\Scripts\python.exe -m streamlit run app.py
if errorlevel 1 pause
