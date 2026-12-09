@echo off
setlocal
title AI Look Remover
cd /d "%~dp0"
set PORT=8777
set URL=http://127.0.0.1:%PORT%/

rem --- already running? just open the page ---
netstat -ano | findstr /r /c:":%PORT% .*LISTENING" >nul
if not errorlevel 1 (
  echo AI Look Remover is already running. Opening %URL%
  start "" "%URL%"
  exit /b 0
)

rem --- find Python ---
set PY=
where py >nul 2>nul && set PY=py -3
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (
  echo [!] Python 3 not found. Install it from https://www.python.org/downloads/ and tick "Add to PATH".
  pause
  exit /b 1
)

rem --- check ffmpeg (needed for Export) ---
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo [!] ffmpeg not found on PATH. The page will open, but Export will not work.
  echo     Install it with:  winget install Gyan.FFmpeg
  echo.
)

rem --- optional: a video dragged onto this file becomes the default clip ---
set SRCARG=
if not "%~1"=="" set SRCARG=--src "%~1"

echo Starting AI Look Remover on %URL%
echo Close this window to stop it.
echo.
start "" /b cmd /c "ping -n 3 127.0.0.1 >nul & start "" "%URL%""
%PY% server.py --port %PORT% %SRCARG%
pause
