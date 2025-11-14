import requests
from bs4 import BeautifulSoup
import smtplib
import ssl
import os
from dotenv import load_dotenv
load_dotenv()
from email.mime.text import MIMEText
from datetime import datetime
import urllib3
# Suppress SSL warnings when bypassing verification
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Email config from environment
EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_TO = os.getenv("EMAIL_TO")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))

LOG_FILE = "ctn_monitor_log.txt"
TODAY = datetime.now().strftime("%Y-%m-%d")

def send_email(subject, message):
    try:
        # Check if email credentials are configured
        if not all([EMAIL_FROM, EMAIL_TO, EMAIL_PASSWORD]):
            print("Email credentials not properly configured. Skipping email.")
            return False
            
        msg = MIMEText(message)
        msg["Subject"] = subject
        msg["From"] = EMAIL_FROM
        msg["To"] = EMAIL_TO

        context = ssl.create_default_context()
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls(context=context)
            server.login(EMAIL_FROM, EMAIL_PASSWORD)
            server.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
        print(f"Email sent successfully: {subject}")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

def check_veritaglobal():
    # Note: Direct CTN Holdings page may not be accessible, trying general search
    url = "https://www.veritaglobal.net/"  # Main VeritaGlobal site
    
    # Headers to mimic a real browser request
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    # Try multiple approaches
    approaches = [
        {"verify": True, "desc": "with SSL verification"},
        {"verify": False, "desc": "without SSL verification"}
    ]
    
    for approach in approaches:
        try:
            print(f"Trying VeritaGlobal check {approach['desc']}...")
            response = requests.get(url, headers=headers, timeout=15, verify=approach["verify"])
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Look for table rows and other elements that might contain case info
                entries = soup.find_all(["tr", "div", "p", "span"])
                
                closure_indicators = []
                total_checked = 0
                
                for entry in entries:
                    text = entry.get_text(strip=True).lower()
                    if text and "ctn" in text:  # Only process text mentioning CTN
                        total_checked += 1
                        # Look for various closure indicators
                        closure_keywords = [
                            "final decree", "order closing case", "case closed", 
                            "dismissed", "discharge", "case terminated", 
                            "final order", "closed case"
                        ]
                        
                        for keyword in closure_keywords:
                            if keyword in text:
                                closure_indicators.append(f"Found '{keyword}': {text[:200]}...")
                                break
                
                if closure_indicators:
                    return f"WARNING: CTN Holdings appears to be CLOSED based on VeritaGlobal ({approach['desc']}):\n" + "\n".join(closure_indicators[:2])
                
                return f"No closure indicators found on VeritaGlobal ({approach['desc']}). Checked {total_checked} elements."
            else:
                print(f"HTTP {response.status_code} received from VeritaGlobal")
                
        except requests.exceptions.SSLError as ssl_err:
            if approach["verify"]:
                print(f"SSL error: {ssl_err}")
                continue  # Try next approach
            else:
                return f"SSL Error (even without verification): {ssl_err}"
        except requests.exceptions.RequestException as req_err:
            print(f"Request error {approach['desc']}: {req_err}")
            continue
        except Exception as e:
            print(f"Unexpected error {approach['desc']}: {e}")
            continue
    
    return "ERROR: Unable to check VeritaGlobal - all connection methods failed"

def check_inforuptcy():
    # Placeholder for actual check; replace with your preferred lookup logic
    return "No closure found on Inforuptcy. (Manual check or custom integration needed)"

def log(message):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as logf:
            logf.write(f"[{TODAY}] {message}\n")
    except Exception as e:
        print(f"Failed to write to log: {e}")
        # Try with ASCII encoding as fallback
        try:
            clean_message = message.encode('ascii', 'ignore').decode('ascii')
            with open(LOG_FILE, "a", encoding="ascii") as logf:
                logf.write(f"[{TODAY}] {clean_message}\n")
        except Exception as e2:
            print(f"Failed to write to log even with ASCII: {e2}")


def get_previous_statuses():
    """Return the last logged VeritaGlobal and Inforuptcy status strings from the log file.

    If no prior log exists or parsing fails, returns (None, None).
    """
    if not os.path.exists(LOG_FILE):
        return None, None

    prev_v_status = None
    prev_i_status = None

    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

        # Walk backwards to find the most recent VeritaGlobal / Inforuptcy lines
        for line in reversed(lines):
            if "Inforuptcy:" in line and prev_i_status is None:
                prev_i_status = line.split("Inforuptcy:", 1)[1].strip()
            if "VeritaGlobal:" in line and prev_v_status is None:
                # Strip date prefix if present, then split on label
                after_label = line.split("VeritaGlobal:", 1)[1]
                prev_v_status = after_label.strip()

            if prev_v_status is not None and prev_i_status is not None:
                break

    except Exception as e:
        print(f"Failed to read previous statuses from log: {e}")
        return None, None

    return prev_v_status, prev_i_status

def main():
    print(f"Starting CTN Holdings monitor check for {TODAY}")
    
    # Read previous statuses from the log (if any) so we can show change indicators
    prev_v_status, prev_i_status = get_previous_statuses()

    v_status = check_veritaglobal()
    i_status = check_inforuptcy()
    
    # Build change indicators versus last run
    change_lines = []
    if prev_v_status is None and prev_i_status is None:
        change_lines.append("No prior log entry found. This may be the first recorded run.")
    else:
        if prev_v_status is not None:
            if v_status.strip() == (prev_v_status or "").strip():
                change_lines.append("VeritaGlobal: status unchanged compared to the previous check.")
            else:
                change_lines.append("VeritaGlobal: status CHANGED compared to the previous check. Please review the docket.")

        if prev_i_status is not None:
            if i_status.strip() == (prev_i_status or "").strip():
                change_lines.append("Inforuptcy: status unchanged compared to the previous check.")
            else:
                change_lines.append("Inforuptcy: status CHANGED compared to the previous check.")

    change_summary = "\n".join(change_lines) if change_lines else "No change information available."
    
    # Create enhanced email report with links, disclaimer, and change indicators
    email_report = f"""Daily CTN Holdings Case Check - {TODAY}

=== AUTOMATED MONITORING RESULTS ===

VeritaGlobal Status:
{v_status}

Inforuptcy Status:
{i_status}

=== CHANGE SINCE LAST CHECK ===

{change_summary}

=== MANUAL VERIFICATION LINKS ===

For manual verification, please check these sources directly:

1. Inforuptcy - CTN Holdings Case (recommended free view):
   https://www.inforuptcy.com/browse-filings/delaware-bankruptcy-court/1:25-bk-10603/bankruptcy-case-ctn-holdings-inc

2. BankruptcyObserver - CTN Holdings summary (chapter and status):
   https://www.bankruptcyobserver.com/bankruptcy-case/ctn-holdings

3. PACERMonitor - CTN Holdings public case page:
   https://www.pacermonitor.com/public/case/57456603/CTN_Holdings,_Inc

4. Official PACER (Delaware Bankruptcy Court, account required):
   https://ecf.deb.uscourts.gov/  (Search case #25-10603 or "CTN Holdings, Inc.")

=== IMPORTANT DISCLAIMER ===

This is an automated monitoring system that searches for common bankruptcy case closure indicators. 

PLEASE NOTE:
- This system may miss important updates or misinterpret information
- Always verify critical information by checking the official court records directly
- Legal status changes may not be immediately reflected on third-party websites
- For official legal advice, consult with a qualified attorney

If you find any discrepancies between this automated report and the actual court records, please update your monitoring criteria accordingly.

---
Generated automatically by CTN Holdings Monitor
Report Time: {TODAY}"""
    
    print("Status check results:")
    print(f"VeritaGlobal: {v_status}")
    print(f"Inforuptcy: {i_status}")
    print("Change summary:")
    print(change_summary)
    
    log(f"VeritaGlobal: {v_status}\nInforuptcy: {i_status}")

    # Send daily report with enhanced information
    send_email("Daily CTN Bankruptcy Monitor", email_report)

    # Send alert if case appears closed
    if "closed" in v_status.lower() or "final decree" in v_status.lower():
        alert_message = f"""URGENT: Potential CTN Holdings Case Closure Detected

{v_status}

IMMEDIATE ACTION REQUIRED:
Please verify this information immediately by checking the official sources:

1. Inforuptcy: https://www.inforuptcy.com/ (Search "CTN Holdings" or "25-10603")
2. Official PACER: https://ecf.deb.uscourts.gov/ (Search case #25-10603)
3. Google Search: "CTN Holdings bankruptcy case 25-10603 Delaware"
4. Contact your legal counsel immediately

This is an automated alert. Please confirm the actual case status through official channels.

Detection Time: {TODAY}"""
        
        send_email("ALERT: CTN Holdings Case CLOSED", alert_message)
        
    print("Monitor check completed.")

if __name__ == "__main__":
    main()
