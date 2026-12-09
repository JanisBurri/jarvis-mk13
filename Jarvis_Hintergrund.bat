@echo off
cd /d "%~dp0"
del mainframe_active.flag 2>nul
start "" "C:\Users\janis\AppData\Local\Python\pythoncore-3.12-64\pythonw.exe" jarvis.pyw
