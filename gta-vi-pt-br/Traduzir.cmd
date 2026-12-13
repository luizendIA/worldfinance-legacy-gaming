@echo off
setlocal
if "%~1"=="" (
  python "%~dp0traduzir.py" "%~dp0exemplo.srt"
) else (
  python "%~dp0traduzir.py" "%~f1"
)
pause
