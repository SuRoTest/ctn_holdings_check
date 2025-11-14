# CTN Holdings Daily Monitor - PowerShell Script
# This script runs the CTN tracker with better error handling and logging

$ScriptDir = "c:\Users\William Lee\Desktop\Coding\ctn_holdings_check"
$LogFile = Join-Path $ScriptDir "automation_log.txt"
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

# Function to write to both console and log file
function Write-Log {
    param($Message)
    $LogEntry = "[$Timestamp] $Message"
    Write-Host $LogEntry
    Add-Content -Path $LogFile -Value $LogEntry
}

Write-Log "========================================="
Write-Log "CTN Holdings Monitor - Starting Execution"
Write-Log "========================================="

try {
    # Change to script directory
    Set-Location -Path $ScriptDir
    Write-Log "Changed to directory: $ScriptDir"
    
    # Run the Python script
    Write-Log "Executing CTN tracker..."
    $result = & python ctn_tracker.py 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Log "CTN tracker completed successfully"
        Write-Log "Output: $result"
    } else {
        Write-Log "CTN tracker failed with exit code: $LASTEXITCODE"
        Write-Log "Error output: $result"
    }
} catch {
    Write-Log "Exception occurred: $($_.Exception.Message)"
} finally {
    Write-Log "========================================="
    Write-Log "Execution completed"
    Write-Log "========================================="
}
