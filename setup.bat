@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set PY=python) else (set PY=py -3)
%PY% -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (echo Dependency installation failed.& pause & exit /b 1)
echo.
echo Python dependencies installed.
echo Install Ollama separately, then run: ollama pull qwen2.5:1.5b
echo Optional semantic search model: ollama pull bge-m3
echo Install Tesseract OCR and Arabic language data for image OCR.
pause
