@echo off
rem Serves the troubleshooter to phones/tablets on the same Wi-Fi.
rem On the phone, open  http://<this PC's IPv4 address>:8560  (the address is listed below).
cd /d "%~dp0src"
echo.
echo  This PC's addresses:
ipconfig | findstr /i "IPv4"
echo.
echo  On your phone (same Wi-Fi) open:  http://THAT-ADDRESS:8560
echo  If Windows Firewall asks, allow Python on Private networks.
echo  Close this window to stop.
echo.
set CPS_WEB=1
set CPS_HOST=0.0.0.0
py main.py
