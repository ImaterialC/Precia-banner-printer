@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONPATH=%~dp0src"
set "PYTHON=python"
if exist "%~dp0.venv\Scripts\python.exe" set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not "%~1"=="" goto command
"%PYTHON%" -B -m precia build || goto failed
"%PYTHON%" -B -m precia preview || goto failed
"%PYTHON%" -B -m precia apply || goto failed
pause
exit /b 0

:command
"%PYTHON%" -B -m precia %*
exit /b %errorlevel%

:failed
echo Precia stopped. Check the message above.
pause
exit /b 1
