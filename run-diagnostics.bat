@echo off
rem Windows launcher: python3 is usually NOT a command on Windows.
rem Try the py launcher first, then python.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py diagnostics\serve.py
  goto :end
)
where python >nul 2>nul
if %errorlevel%==0 (
  python diagnostics\serve.py
  goto :end
)
echo Python was not found via "py" or "python".
echo If Python is installed, its folder may not be on PATH.
echo Try:  py --version   and   where python
pause
:end
