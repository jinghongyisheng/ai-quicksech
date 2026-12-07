#!/usr/bin/env bash
# dweb 后台监测工具管理:start|stop|status
cd "$(dirname "$0")" || exit 1
PIDFILE=/tmp/dweb_admin.pid
case "$1" in
  start)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then echo "already running pid=$(cat "$PIDFILE")"; exit 0; fi
    nohup python3 admin/admin_server.py > /tmp/dweb_admin.log 2>&1 &
    echo $! > "$PIDFILE"; sleep 1; echo "admin started pid=$(cat "$PIDFILE") port=8790";;
  stop)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then kill "$(cat "$PIDFILE")" && rm -f "$PIDFILE" && echo stopped; else echo "not running"; fi;;
  status)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then echo "running pid=$(cat "$PIDFILE")"; else echo "not running"; fi;;
  *) echo "usage: run_admin.sh start|stop|status";;
esac
