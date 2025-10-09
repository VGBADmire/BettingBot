import win32com.client as win32
import subprocess
import pandas as pd
import io

def get_html_from_subprocess():
    # Run scraper script
    result = subprocess.run(
        ["python", r"C:\Users\vgb\GitHub\BettingBot\Betting_data_new.py"],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    if result.stderr:
        print("⚠️ Fejl fra Betting_data_new.py:", result.stderr)

    output = result.stdout.strip()
    if not output:
        print("⚠️ Ingen output fanget fra Betting_data_new.py")
        return "<p>Ingen data tilgængelig</p>"

    # Case 1: Already HTML table
    if "<table" in output.lower():
        return output

    # Case 2: Try parsing as CSV
    try:
        df = pd.read_csv(io.StringIO(output))
        return dataframe_to_styled_html(df)
    except Exception as e:
        print("⚠️ Kunne ikke parse som CSV:", e)

    # Case 3: Fallback: show raw text
    return f"<pre>{output}</pre>"

def dataframe_to_styled_html(df):
    # Build HTML manually with inline styles for Outlook compatibility
    html = "<table style='border-collapse: collapse; width: 100%; font-family: Arial, sans-serif;'>"
    
    # Header row with colored background
    html += "<tr>"
    for col in df.columns:
        html += (
            f"<th style='border: 1px solid #333; padding: 8px; "
            f"text-align:left; background-color:#4CAF50; color:white;'>"
            f"{col}</th>"
        )
    html += "</tr>"
    
    # Data rows with alternating colors
    for i, row in df.iterrows():
        bg_color = "#f2f2f2" if i % 2 else "#ffffff"  # striped look
        html += f"<tr style='background-color:{bg_color};'>"
        for col in df.columns:
            html += f"<td style='border: 1px solid #333; padding: 8px;'>{row[col]}</td>"
        html += "</tr>"
    
    html += "</table>"
    return html

def create_email_body(name, html_table):
    greeting = f"<p style='font-size:16px; font-family:Arial, sans-serif;'>Hej {name},</p>"
    intro = "<p style='font-size:14px; font-family:Arial, sans-serif;'>Dette er de ekspertforslag, der er tilgængelige idag:</p>"
    return greeting + intro + html_table

def send_email(subject, html_body, to="vgb@admire.dk;krh@admire.dk"):
    outlook = win32.Dispatch("Outlook.Application")
    mail = outlook.CreateItem(0)
    mail.To = to
    mail.Subject = subject
    mail.HTMLBody = html_body
    mail.Send()
    print("✅ Email sendt til:", to)

# Main
recipient_name = "Kasper"
html_table = get_html_from_subprocess()
email_body = create_email_body(recipient_name, html_table)
recipient_emails = "vgb@admire.dk;krh@admire.dk"
send_email("Dagens Bettingtips", email_body)