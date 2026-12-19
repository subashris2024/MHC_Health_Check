@echo off
cd /d "%~dp0"
echo Installing Flask (first time only)...
python -m pip install -q -r requirements.txt
echo Starting MHC System... Chrome will open automatically.
python app.py
pause
