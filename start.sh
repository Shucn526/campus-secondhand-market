#!/usr/bin/env bash
# =====================================================================
# 浙江工业大学之江学院 · 校园二手交易平台 一键启动脚本 (macOS / Linux)
# 用法：chmod +x start.sh stop.sh && ./start.sh
# 自定义端口：PORT=9000 ./start.sh
# =====================================================================
set -e
cd "$(dirname "$0")"

PORT="${PORT:-8276}"
PID_FILE=".server.pid"
LOG_DIR="logs"
LOG_FILE="$LOG_DIR/server.log"
mkdir -p "$LOG_DIR"

if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "[错误] 未找到 python3 或 python，请先安装 Python 3。"
  exit 1
fi

if [ -f "$PID_FILE" ]; then
  OLD_PID=$(cat "$PID_FILE" 2>/dev/null || true)
  if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
    echo "[提示] 平台已在运行中（PID: ${OLD_PID}）"
    echo "访问地址: http://127.0.0.1:$PORT"
    exit 0
  fi
  rm -f "$PID_FILE"
fi

if command -v lsof >/dev/null 2>&1; then
  OCCUPIED=$(lsof -ti tcp:"$PORT" 2>/dev/null || true)
  if [ -n "$OCCUPIED" ]; then
    echo "[错误] 端口 $PORT 已被进程 $OCCUPIED 占用，请先执行 ./stop.sh 或更换端口（PORT=其他端口 ./start.sh）。"
    exit 1
  fi
fi

echo "正在启动 浙江工业大学之江学院 · 校园二手交易平台 ..."
nohup "$PY" app.py --host 127.0.0.1 --port "$PORT" >> "$LOG_FILE" 2>&1 &
NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

for _ in $(seq 1 20); do
  if command -v curl >/dev/null 2>&1; then
    if curl -s "http://127.0.0.1:$PORT/api/status" 2>/dev/null | grep -q '"ready": true'; then
      echo "[成功] 服务已启动，PID: $NEW_PID"
      echo "访问地址: http://127.0.0.1:$PORT/index.html"
      echo "日志文件: $LOG_FILE"
      echo "停止命令: ./stop.sh"
      exit 0
    fi
  else
    if "$PY" -c "import urllib.request,sys; sys.exit(0 if b'ready' in urllib.request.urlopen('http://127.0.0.1:$PORT/api/status',timeout=1).read() else 1)" 2>/dev/null; then
      echo "[成功] 服务已启动，PID: $NEW_PID"
      echo "访问地址: http://127.0.0.1:$PORT/index.html"
      exit 0
    fi
  fi
  sleep 0.5
done

echo "[失败] 服务启动超时，请查看日志: $LOG_FILE"
rm -f "$PID_FILE"
exit 1
