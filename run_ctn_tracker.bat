@echo off
REM CTN Holdings Daily Monitor - Automated Execution Script
REM This script runs the CTN tracker and logs the execution

echo ========================================
echo CTN Holdings Monitor - %date% %time%
echo ========================================

REM Change to the script directory
cd /d "c:\Users\William Lee\Desktop\Coding\ctn_holdings_check"

REM Run the Python script and capture output
echo Running CTN tracker...
python ctn_tracker.py

REM Check if the script ran successfully
if %errorlevel% equ 0 (
    echo CTN tracker completed successfully at %time%
) else (
    echo CTN tracker failed with error code %errorlevel% at %time%
)

echo ========================================
echo Execution completed at %time%
echo ========================================

REM Optional: Uncomment the next line if you want to see the output when running manually
REM pause
