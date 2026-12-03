#!/bin/bash
# restart the web test server
pkill -f "src/main.py" ; pkill -f "python3 main.py"; sleep 1
# a synthetic 2-inverter monitoring export for the ?mon=1 sweep routes (Strings -> Performance check -> Monitoring data)
python3 "$(dirname "$0")/../tools/check_monimport_js.py" --write-fixture /tmp/cps_mon_test.xls > /dev/null
cd "$(dirname "$0")/../src" && (CPS_WEB=1 CPS_TEST_MONFILE=/tmp/cps_mon_test.xls nohup python3 main.py > /tmp/app.log 2>&1 &)
sleep 6
