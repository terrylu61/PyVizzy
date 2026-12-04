@echo off
rem Chinese window. The English window is PyVizzy-Bindings.cmd.
cd /d "%~dp0"
python -m pyvizzy bindings --lang zh
if errorlevel 1 pause
