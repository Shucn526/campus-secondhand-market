#!/usr/bin/env bash
# =====================================================================
# 浙江工业大学之江学院 · 校园二手交易平台 一键停止脚本 (macOS / Linux)
# 用法：./stop.sh
# =====================================================================
cd "$(dirname "$0")"

PORT="${PORT:-8276}"
PID_FILE=".server.pid"
STOPPED=0

stop_pid() {
  pid="$1"
  if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
    kill "$pid" 2>/dev/null || true
    for _ in $(seq 1 10); do
      kill -0 "$pid" 2>/dev/null || break
      sleep 0.3
    done
    if kill -0 "$pid" 2>/dev/null; then
      kill -9 "$pid" 2>/dev/null || true
    fi
    echo "[信息] 已停止服务进程 PID: $pid"
    STOPPED=1
  fi
}

if [ -f "$PID_FILE" ]; then
  stop_pid "$(cat "$PID_FILE" 2>/dev/null || true)"
  rm -f "$PID_FILE"
fi

if command -v lsof >/dev/null 2>&1; then
  for pid in $(lsof -ti tcp:"$PORT" 2>/dev/null || true); do
    CMD=$(ps -p "$pid" -o command= 2>/dev/null || true)
    case "$CMD" in
      *app.py*) stop_pid "$pid" ;;
    esac
  done
fi

if [ "$STOPPED" -eq 0 ]; then
  echo "[提示] 未发现正在运行的校园二手交易平台服务。"
else
  echo "[成功] 校园二手交易平台已停止。"
fi
