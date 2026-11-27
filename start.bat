@echo off
chcp 65001 >nul
echo Запуск SiteForge Studio...
where py >nul 2>nul
if %errorlevel%==0 (
    py app.py
) else (
    python app.py
)
pause
