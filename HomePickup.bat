@echo off
setlocal
cd /d "%~dp0" || exit /b 1
call Precia.bat build --kind pickup-home || goto failed
for %%I in (10425 10427) do (
    call Precia.bat preview --kind pickup-home --id %%I || goto failed
    call Precia.bat apply --kind pickup-home --id %%I || goto failed
)
pause
exit /b 0

:failed
echo Home Pickup stopped. Check the message above.
pause
exit /b 1
