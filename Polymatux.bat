@echo off
title Polymatux — Sócrates de Silicio
cd /d "%~dp0"
start "" /B "venv\Scripts\pythonw.exe" "interfaz_polymatux.py"
exit
