@echo off
title Cinema Booking System - Refresh Demo Data
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\refresh-data.ps1"
echo.
echo Press any key to close this window...
pause > nul
