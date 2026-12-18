@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
echo B760ITX D4 ^| OpenCore 1.0.8 ^| MacPro7,1
echo First installation only. Have your wired Ethernet MAC ready.
echo To keep an existing identity, close now and follow --reuse in README.md.
echo.
pause
where py.exe >nul 2>nul
if errorlevel 1 (
  python build.py --new
) else (
  py -3 build.py --new
)
set "result=%ERRORLEVEL%"
pause
exit /b %result%
