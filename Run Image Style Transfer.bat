@echo off
setlocal

echo =========================================
echo Image Style Transformation Package CLI
echo =========================================
echo.

:: Setup virtual environment if it doesn't exist
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate

:: Install project in editable mode
echo Ensuring package and dependencies are installed...
pip install -e .

:: Check API key
if "%GEMINI_API_KEY%"=="" (
    if not exist .env (
        set /p GEMINI_API_KEY="Please enter your Gemini API Key: "
        echo GEMINI_API_KEY=%GEMINI_API_KEY% > .env
    )
)

echo Running style transfer CLI...
image-style-transfer

pause
