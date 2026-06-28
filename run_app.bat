@echo off
setlocal
cd /d "%~dp0"

echo Menjalankan SmartArchive AI...
echo.

python -m pip install -r requirements.txt
python -c "from smart_archive.bootstrap import ensure_project_assets; ensure_project_assets()"
python -m streamlit run app.py

pause
