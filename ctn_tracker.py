import requests
from bs4 import BeautifulSoup
import smtplib
import ssl
import os
from email.mime.text import MIMEText
from datetime import datetime

# Email config from environment
EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_TO = os.getenv("EMAIL_TO")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))

LOG_FILE = "ctn_monitor_log.txt"
TODAY = datetime.now().strftime("%Y-%m-%d")

def send_email(subject, message):
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO

    context = ssl.create_default_context()
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls(context=context)
        server.login(EMAIL_FROM, EMAIL_PASSWORD)
        server.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())

def check_veritaglobal():
    url = "https://www.veritaglobal.net/ctnholdings/docket"  # Main docket page
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        entries = soup.find_all("tr")
        for entry in entries:
            text = entry.get_text().lower()
            if "final decree" in text or "order closing case" in text:
                return f"⚠️ CTN Holdings appears to be CLOSED based on VeritaGlobal: \n{text.strip()}"
        return "No closure found on VeritaGlobal."
    except Exception as e:
        return f"Error checking VeritaGlobal: {e}"

def check_inforuptcy():
    # Placeholder for actual check; replace with your preferred lookup logic
    return "No closure found on Inforuptcy. (Manual check or custom integration needed)"

def log(message):
    with open(LOG_FILE, "a") as logf:
        logf.write(f"[{TODAY}] {message}\n")

def main():
    v_status = check_veritaglobal()
    i_status = check_inforuptcy()
    full_status = f"Daily CTN Holdings Case Check — {TODAY}\n\nVeritaGlobal:\n{v_status}\n\nInforuptcy:\n{i_status}"
    log(full_status)

    send_email("📋 Daily CTN Bankruptcy Monitor", full_status)

    if "closed" in v_status.lower() or "final decree" in v_status.lower():
        send_email("⚠️ CTN Holdings Case CLOSED", v_status)

if __name__ == "__main__":
    main()
