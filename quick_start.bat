@echo off
REM 快速启动和验证脚本 - Windows 版本
REM 用于快速部署和验证流式输出功能

echo ============================================================
echo  QQ机器人流式输出功能 - 快速启动脚本
echo ============================================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 未安装或未在 PATH 中
    echo 请先安装 Python 3.10+
    pause
    exit /b 1
)

echo [OK] Python 已安装
python --version
echo.

REM 检查关键文件
echo [检查] 检查文件完整性...
if not exist "function\message_streamer.py" (
    echo [ERROR] 缺少文件: function\message_streamer.py
    pause
    exit /b 1
)
echo [OK] function\message_streamer.py 已找到

if not exist "function\websocket_server.py" (
    echo [ERROR] 缺少文件: function\websocket_server.py
    pause
    exit /b 1
)
echo [OK] function\websocket_server.py 已找到

if not exist "test_message_streamer.py" (
    echo [WARNING] 缺少文件: test_message_streamer.py
) else (
    echo [OK] test_message_streamer.py 已找到
)
echo.

REM 运行测试
echo [开始] 运行功能测试...
echo ============================================================
python test_message_streamer.py
echo ============================================================
echo.

if errorlevel 1 (
    echo [ERROR] 测试失败！
    pause
    exit /b 1
) else (
    echo [OK] 所有测试通过！
)
echo.

REM 显示后续步骤
echo ============================================================
echo  部署完成！
echo ============================================================
echo.
echo 后续步骤:
echo   1. 重启 QQ 机器人服务
echo   2. 在测试群组发送消息
echo   3. 观察机器人是否分句回复
echo.
echo 查看详细文档:
echo   - ONE_PAGE_SUMMARY.md (一页纸总结)
echo   - USAGE_GUIDE.md (使用指南)
echo   - EFFECT_DEMO.md (效果演示)
echo.
echo 快速启动服务:
echo   python main.py
echo.
echo ============================================================
pause
