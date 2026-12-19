@echo off
rem Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
setlocal
set "CONFIG=%~1"
if not defined CONFIG set "CONFIG=%~dp0config.json"
python "%~dp0create.py" "%CONFIG%"
exit /b %errorlevel%
