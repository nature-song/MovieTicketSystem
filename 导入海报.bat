@echo off
title Cinema Booking System - Import Posters
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\import-posters.ps1"
echo.
echo Press any key to close this window...
pause > nul
