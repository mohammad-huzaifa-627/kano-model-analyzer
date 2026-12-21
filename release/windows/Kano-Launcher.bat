@echo off
setlocal
set "PATH=%~dp0;%PATH%"

echo Welcome to Kano Analyzer.
echo Examples:
echo   kano analyze survey.csv
echo   kano suggest ^<url^>
echo   kano serve
echo   kano --help
echo.

if not "%~1"=="" (
    kano analyze "%~1"
    echo.
)

cmd /k
