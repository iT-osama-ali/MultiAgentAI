@echo off
echo ========================================
echo MultiAgentAI
echo ========================================
echo.

REM Check if Docker is running
docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running!
    echo.
    echo Please start Docker Desktop and try again.
    echo.
    pause
    exit /b 1
)

echo [OK] Docker is running
echo.

REM Check if .env file exists
if not exist "backend\.env" (
    echo [WARNING] backend\.env file not found!
    echo.
    echo Please create backend\.env and add your API keys.
    echo You can copy from backend\.env.example
    echo.
    pause
    exit /b 1
)

echo [OK] Environment file found
echo.

REM Check if API key is configured
findstr /C:"OPENAI_API_KEY=sk-" backend\.env >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] OpenAI API key not configured!
    echo.
    echo Please edit backend\.env and add your OpenAI API key.
    echo It should look like: OPENAI_API_KEY=sk-proj-...
    echo.
    echo Get your key from: https://platform.openai.com/api-keys
    echo.
    pause
    exit /b 1
)

echo [OK] API key configured
echo.
echo ========================================
echo Starting application...
echo ========================================
echo.
echo This will take 5-10 minutes on first run.
echo.
echo Once started, access:
echo   Frontend: http://localhost:3000
echo   API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the application.
echo ========================================
echo.

docker-compose up --build

echo.
echo ========================================
echo Application stopped
echo ========================================
pause
