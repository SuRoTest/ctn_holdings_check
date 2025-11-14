# CTN Holdings Monitor - Automation Setup Guide

## Overview
This guide will help you set up automated daily execution of the CTN Holdings bankruptcy monitor at 5:00 PM every day using Windows Task Scheduler.

## Files Created
- `run_ctn_tracker.bat` - Windows batch file for execution
- `run_ctn_tracker.ps1` - PowerShell script (alternative)
- `automation_log.txt` - Will be created to log automation activities

## Method 1: Windows Task Scheduler Setup (Recommended)

### Step 1: Open Task Scheduler
1. Press `Win + R` to open Run dialog
2. Type `taskschd.msc` and press Enter
3. Task Scheduler will open

### Step 2: Create Basic Task
1. In the right panel, click **"Create Basic Task..."**
2. Name: `CTN Holdings Daily Monitor`
3. Description: `Daily bankruptcy case monitoring for CTN Holdings at 5:00 PM`
4. Click **Next**

### Step 3: Set Trigger (When to Run)
1. Select **"Daily"**
2. Click **Next**
3. Set Start date to today or desired start date
4. Set Time to **5:00:00 PM** (17:00)
5. Set "Recur every" to **1 days**
6. Click **Next**

### Step 4: Set Action (What to Run)
1. Select **"Start a program"**
2. Click **Next**
3. In "Program/script" field, enter the full path to your batch file:
   ```
   c:\Users\William Lee\Desktop\Coding\ctn_holdings_check\run_ctn_tracker.bat
   ```
4. Leave "Add arguments" and "Start in" fields empty
5. Click **Next**

### Step 5: Finish Setup
1. Review the summary
2. Check **"Open the Properties dialog for this task when I click Finish"**
3. Click **Finish**

### Step 6: Advanced Settings (Optional but Recommended)
In the Properties dialog that opens:

#### General Tab:
- Check **"Run whether user is logged on or not"**
- Check **"Run with highest privileges"**
- Configure for: **Windows 10** (or your Windows version)

#### Conditions Tab:
- Uncheck **"Start the task only if the computer is on AC power"** (if laptop)
- Check **"Wake the computer to run this task"** (if desired)

#### Settings Tab:
- Check **"Allow task to be run on demand"**
- Check **"Run task as soon as possible after a scheduled start is missed"**
- If task fails, restart every: **1 minute**, attempt restart up to: **3 times**

Click **OK** to save all settings.

## Method 2: Command Line Setup (Alternative)

You can also create the scheduled task using Command Prompt:

```cmd
schtasks /create /tn "CTN Holdings Daily Monitor" /tr "c:\Users\William Lee\Desktop\Coding\ctn_holdings_check\run_ctn_tracker.bat" /sc daily /st 17:00 /f
```

## Testing Your Setup

### Test the Batch File Manually:
1. Open Command Prompt
2. Navigate to your project folder:
   ```cmd
   cd "c:\Users\William Lee\Desktop\Coding\ctn_holdings_check"
   ```
3. Run the batch file:
   ```cmd
   run_ctn_tracker.bat
   ```

### Test the Scheduled Task:
1. In Task Scheduler, find your task in the Task Scheduler Library
2. Right-click on "CTN Holdings Daily Monitor"
3. Select **"Run"**
4. Check the "Last Run Result" column - it should show "Success (0x0)"

## Monitoring and Logs

### Check Execution Logs:
- **Python script logs**: Check `ctn_monitor_log.txt` for script execution details
- **Automation logs**: Check `automation_log.txt` for PowerShell execution details (if using PS script)
- **Task Scheduler logs**: In Task Scheduler, select your task and check the "History" tab

### Email Notifications:
The script will automatically send email notifications to the configured email addresses:
- Daily status report at 5:00 PM
- Immediate alert if case closure is detected

## Troubleshooting

### Common Issues:

1. **Task shows "Running" but never completes:**
   - Check if Python is in your system PATH
   - Try using full path to python.exe in the batch file

2. **Task fails with error:**
   - Check the "History" tab in Task Scheduler for error details
   - Ensure the batch file path is correct
   - Run the batch file manually to test

3. **Email not sending:**
   - Verify your `.env` file has correct email credentials
   - Check if Gmail App Passwords are being used (not regular password)

4. **Script can't access website:**
   - Check your internet connection
   - The script has built-in SSL fallback mechanisms

### Updating the Schedule:
To change the time or frequency:
1. Open Task Scheduler
2. Find your task and right-click → Properties
3. Go to "Triggers" tab
4. Edit the existing trigger or create a new one

## Security Notes
- The task runs with your user privileges
- Email credentials are stored in the `.env` file
- Consider using Gmail App Passwords instead of your main password
- The script logs are stored locally and may contain sensitive information

## Next Steps
1. Set up the scheduled task using Method 1 above
2. Test it by running manually first
3. Wait for 5:00 PM to see if it runs automatically
4. Check logs and email to confirm it's working
5. Monitor for a few days to ensure reliability

Your CTN Holdings monitor will now run automatically every day at 10:10 AM!
