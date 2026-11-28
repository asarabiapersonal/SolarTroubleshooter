#!/bin/bash
# restart the web test server
pkill -f "src/main.py" ; pkill -f "python3 main.py"; sleep 1
cd "$(dirname "$0")/../src" && (CPS_WEB=1 nohup python3 main.py > /tmp/app.log 2>&1 &)
sleep 6
