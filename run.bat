@echo off
setlocal
cd /d "%~dp0"
title Secure File Integrity System

rem --- find Python (py launcher first, then python) ---
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
    echo Python 3.9 or newer was not found.
    echo Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during setup.
    pause
    exit /b 1
)

rem --- private virtual environment so nothing else on the PC is touched ---
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo Could not create the virtual environment.
        pause
        exit /b 1
    )
)

rem --- install dependencies only when requirements.txt changed ---
fc /b requirements.txt .venv\requirements.installed >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies - this needs internet the first time...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>&1
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Dependency installation failed. Check your internet connection.
        pause
        exit /b 1
    )
    copy /y requirements.txt .venv\requirements.installed >nul
)

".venv\Scripts\python.exe" -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo This Python has no Tkinter. Reinstall Python from python.org
    echo and keep "tcl/tk and IDLE" ticked.
    pause
    exit /b 1
)

echo Starting application...
".venv\Scripts\python.exe" main.py
if errorlevel 1 pause
endlocal
