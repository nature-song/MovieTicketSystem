@echo off
title Cinema Booking System - Start
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1"
echo.
echo Press any key to close this window...
pause > nul
