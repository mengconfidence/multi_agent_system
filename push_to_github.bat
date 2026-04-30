@echo off
echo ========================================
echo   GitHub 推送脚本
echo ========================================
echo.

cd /d "%~dp0"

echo 正在推送到 GitHub...
echo.

git push -u origin main

echo.
echo ========================================
echo   推送完成！
echo ========================================
pause
