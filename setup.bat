@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv || goto :fail
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto :fail
.venv\Scripts\python.exe download_model.py || goto :fail
.venv\Scripts\python.exe -m pytest || goto :fail
echo.
echo SETUP DONE. Now double-click run.bat
pause
exit /b 0
:fail
echo.
echo SETUP FAILED. Copy the messages above and send them.
pause
exit /b 1
