@echo off
REM Batch file to run the diff copy script
REM Changes to the script's directory and executes the Python script

REM Change to the directory where this batch file is located
cd /d "%~dp0"

REM Run the Python script
python diff_copy.py

REM Pause to see the output (remove this line if you don't want to pause)
pause
