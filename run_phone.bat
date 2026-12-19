@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run setup.bat first.& pause & exit /b 1)
echo WARNING: This exposes the app to devices on your local network.
echo Use only a trusted private Wi-Fi network. Do not use public Wi-Fi.
echo Restrict Windows Firewall access to Private networks only.
ipconfig | findstr /i "IPv4"
.venv\Scripts\python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
pause
