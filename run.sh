#!/usr/bin/env sh
# 前台直接运行模式（Ctrl+C 停止）；后台一键启停请使用 ./start.sh 与 ./stop.sh
cd "$(dirname "$0")" || exit 1
exec python3 app.py "$@"
