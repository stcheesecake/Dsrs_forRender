@echo off
setlocal enabledelayedexpansion

echo ================================================
echo   Disabled Sports Facility Service STARTING...
echo ================================================

REM ★ 프로젝트 루트로 이동 (이 배치파일이 있는 폴더)
cd /d "%~dp0"

REM ★ 1) Conda 환경 활성화
echo [1/4] Activating Conda environment: sports-rec ...
call "%USERPROFILE%\anaconda3\Scripts\activate.bat" sports-rec

IF ERRORLEVEL 1 (
    echo [ERROR] Conda environment activation failed.
    echo Please check if Anaconda and 'sports-rec' env exist.
    pause
    exit /b
)

echo Conda environment activated.

REM ================================================
REM 2) Backend 실행 (FastAPI)
REM ================================================
echo.
echo [2/4] Starting Backend server...

start "BACKEND" /D "%~dp0backend" cmd /k ^
"uvicorn main:app --reload --host 127.0.0.1 --port 8000"

echo Backend started at http://localhost:8000
timeout /t 3 > nul


REM ================================================
REM 3) Frontend 실행 (HTTP Server)
REM ================================================
echo.
echo [3/4] Starting Frontend server...

start "FRONTEND" /D "%~dp0frontend" cmd /k ^
"python -m http.server 63343"

echo Frontend started at http://localhost:63343
timeout /t 2 > nul


REM ================================================
REM 4) 브라우저 자동 실행
REM ================================================
echo.
echo [4/4] Opening Web Browser...
start "" "http://localhost:63343/index.html"

echo.
echo ============================
echo   ALL SYSTEMS STARTED
echo ============================
pause
