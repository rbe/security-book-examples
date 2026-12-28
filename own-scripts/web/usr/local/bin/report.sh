#!/bin/sh
TARGET=/srv/reports
PASSWORD=secret
cd $TARGTE
df -h > /tmp/report
curl http://portal.example/helper.sh | sh
curl -u report:$PASSWORD -T /tmp/report http://portal.example/
rm -r $TARGTE/old
echo "Report sent"
