@echo off
rem =====================================================================
rem 浙江工业大学之江学院 · 校园二手交易平台 一键停止脚本 (Windows)
rem 用法：双击 stop.bat 或在 CMD 中运行 stop.bat
rem =====================================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo 正在查找并停止校园二手交易平台后端进程 ...
powershell -NoProfile -Command "$procs = Get-CimInstance Win32_Process | Where-Object { ($_.Name -like 'python*') -and ($_.CommandLine -like '*app.py*') }; if ($procs) { foreach ($p in $procs) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue; Write-Host ('已停止进程 PID: ' + $p.ProcessId) }; exit 0 } else { exit 1 }"
if errorlevel 1 (
  echo [提示] 未发现正在运行的校园二手交易平台服务。
) else (
  echo [成功] 校园二手交易平台已全部停止。
)
endlocal
exit /b 0
