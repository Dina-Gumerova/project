@echo off
cd /d "%~dp0"
python start.py --prepare
if errorlevel 1 goto done
.venv\Scripts\python.exe manage.py createsuperuser
:done
pause
