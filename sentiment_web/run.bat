@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [run.bat] 폴더: %CD%
echo [run.bat] __pycache__ 삭제 후 python -B 로 실행합니다.
for /d /r %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d" 2>nul
where python >nul 2>&1
if errorlevel 1 (
  echo python 이 PATH 에 없습니다. Python 설치 후 다시 시도하세요.
  pause
  exit /b 1
)
python -B -u app.py
pause
