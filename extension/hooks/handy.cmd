@echo off
rem Handy: remembers what a Claude Code session is doing. Reads nothing, prints nothing.
if "%CLAUDE_CODE_SESSION_ID%"=="" exit /b 0
set "HANDY_DIR=%~dp0sessions"
set "HANDY_FILE=%HANDY_DIR%\%CLAUDE_CODE_SESSION_ID%"
set "HANDY_STATE=%~1"
if "%~1"=="end" goto end
if not exist "%HANDY_DIR%" md "%HANDY_DIR%" 2>nul
if "%~1"=="helper" goto helper
if "%~1"=="helper-done" goto helperdone
if "%~1"=="after" goto after
if "%~1"=="stopped" goto stopped
if exist "%HANDY_FILE%.stop" del "%HANDY_FILE%.stop" 2>nul
goto write
:after
rem a tool that reports after the user pressed Stop must not wake Handy up
if exist "%HANDY_FILE%.stop" exit /b 0
set "HANDY_STATE=working"
goto write
:stopped
(>"%HANDY_FILE%.stop" echo stop) 2>nul
for /l %%n in (1,1,20) do if exist "%HANDY_FILE%.%%n" rd "%HANDY_FILE%.%%n" 2>nul
set "HANDY_STATE=idle"
:write
(>"%HANDY_FILE%" echo %HANDY_STATE% "%CLAUDE_PROJECT_DIR%") 2>nul
exit /b 0
rem every helper takes a numbered folder: making and removing one is safe when several start at once
:helper
for /l %%n in (1,1,20) do md "%HANDY_FILE%.%%n" 2>nul && exit /b 0
exit /b 0
:helperdone
for /l %%n in (20,-1,1) do rd "%HANDY_FILE%.%%n" 2>nul && exit /b 0
exit /b 0
:end
del "%HANDY_FILE%" "%HANDY_FILE%.stop" 2>nul
for /l %%n in (1,1,20) do if exist "%HANDY_FILE%.%%n" rd "%HANDY_FILE%.%%n" 2>nul
exit /b 0
