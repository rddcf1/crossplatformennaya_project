@echo off
setlocal
cd /d "%~dp0"
set "PATH=C:\msys64\ucrt64\bin;%PATH%"
if not exist bin mkdir bin
for %%N in (1 2 3) do (
  gcc -std=c99 -Wall -Wextra -Wpedantic -Werror src/task%%N.c -o bin/task%%N.exe
  if errorlevel 1 exit /b 1
)
echo Tasks 1-3: compilation passed without warnings.
