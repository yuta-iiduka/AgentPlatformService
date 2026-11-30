@echo off
setlocal

cd %~dp0

set "VENV_DIR=.\.venv"

rem 仮想環境を有効化
call "%VENV_DIR%\Scripts\activate.bat" 
python ap.py 
call deactivate

exit /b