@echo off
rem =====================================================================
rem 浙江工业大学之江学院 · 校园二手交易平台 一键启动脚本 (Windows)
rem 用法：双击 start.bat 或在 CMD 中运行 start.bat
rem =====================================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0"
if "%PORT%"=="" set PORT=8276
set "LOG_DIR=logs"
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"

set "PY=python"
where python >nul 2>nul
if errorlevel 1 (
  where py >nul 2>nul
  if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3 并在安装时勾选 Add to PATH。
    pause
    exit /b 1
  )
  set "PY=py"
)

netstat -ano | findstr /R /C:":%PORT% .*LISTENING" >nul 2>nul
if not errorlevel 1 (
  echo [提示] 端口 %PORT% 已有服务监听，平台可能已经在运行：
  echo 浏览器访问 http://127.0.0.1:%PORT%
  exit /b 0
)

echo 正在启动 浙江工业大学之江学院 · 校园二手交易平台 ...
start "ZJUT-ZJ-CampusMarket" /min %PY% app.py --host 127.0.0.1 --port %PORT%

set /a COUNT=0
:WAIT_LOOP
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:%PORT%/api/status -TimeoutSec 1; if ($r.Content -match 'ready') { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>nul
if not errorlevel 1 goto START_OK
set /a COUNT+=1
if %COUNT% GEQ 20 goto START_FAIL
timeout /t 1 /nobreak >nul
goto WAIT_LOOP

:START_OK
echo [成功] 服务已启动：http://127.0.0.1:%PORT%
echo 停止服务请双击 stop.bat 或执行 stop.bat。
endlocal
exit /b 0

:START_FAIL
echo [失败] 服务启动超时，请检查 Python 环境或端口 %PORT% 是否被占用。
pause
endlocal
exit /b 1
