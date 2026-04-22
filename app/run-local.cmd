@echo off
setlocal

cd /d "%~dp0"
call .venv\Scripts\activate.bat

for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
  if not "%%A"=="" if not "%%A:~0,1%%"=="#" set "%%A=%%B"
)

python main.py
