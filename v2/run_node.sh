#!/usr/bin/env bash
# dweb 节点服务常驻管理:start|stop|status|logs
cd "$(dirname "$0")" || exit 1
PIDFILE=/tmp/dweb_node.pid
case "$1" in
  start)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "already running pid=$(cat "$PIDFILE")"; exit 0
    fi
    nohup python3 node_server.py --port 8787 > /tmp/dweb_node.log 2>&1 &
    echo $! > "$PIDFILE"
    sleep 1
    echo "node started pid=$(cat "$PIDFILE") port=8787 (identity in ~/.config/dweb/)"
    ;;
  stop)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      kill "$(cat "$PIDFILE")" && rm -f "$PIDFILE" && echo stopped
    else
      echo "not running"
    fi
    ;;
  status)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "running pid=$(cat "$PIDFILE")"
    else
      echo "not running"
    fi
    ;;
  logs)
    tail -20 /tmp/dweb_node.log
    ;;
  *)
    echo "usage: run_node.sh start|stop|status|logs"
    ;;
esac