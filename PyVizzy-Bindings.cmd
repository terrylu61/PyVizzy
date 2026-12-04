@echo off
cd /d "%~dp0"
python -m pyvizzy bindings
if errorlevel 1 pause
