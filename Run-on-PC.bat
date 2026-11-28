@echo off
rem Opens the troubleshooter as a desktop window. First run installs Flet.
cd /d "%~dp0src"
py -m pip show flet >nul 2>&1 || py -m pip install flet==1.1.4
py main.py
