@echo off
rem English window. The Chinese window is PyVizzy-Bindings.zh-cn.cmd.
cd /d "%~dp0"
python -m pyvizzy bindings --lang en
if errorlevel 1 pause
