@echo off
title Cinema Booking System - Stop
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\stop.ps1"
echo.
echo Press any key to close this window...
pause > nul
