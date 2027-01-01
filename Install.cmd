@echo off
setlocal
pushd "%~dp0" || exit /b 1
py -3.12 -I -B -X utf8 install.py %*
set "rc=%errorlevel%"
popd
if "%~1"=="" pause
exit /b %rc%
