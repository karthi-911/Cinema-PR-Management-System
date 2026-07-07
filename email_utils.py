import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")

def send_invitation_email(receiver_email,
                          receiver_name,
                          event_name,
                          venue,
                          event_date):

    print("Receiver Email =", receiver_email)

    subject = f"🎬 Invitation - {event_name}"

    html = f"""
<!DOCTYPE html>
<html>

<body style="margin:0;padding:0;background:#111111;font-family:Arial,Helvetica,sans-serif;">

<table width="100%" cellpadding="0" cellspacing="0" style="background:#111111;padding:40px 0;">

<tr>

<td align="center">

<table width="700" cellpadding="0" cellspacing="0"
style="
background:white;
border-radius:18px;
overflow:hidden;
box-shadow:0 0 25px rgba(0,0,0,.35);
">

<tr>

<td
style="
background:linear-gradient(90deg,#000000,#222222);
padding:30px;
text-align:center;
">

<h1 style="margin:0;color:#FFD700;">
🎬 Cinema PR Management System
</h1>

<p style="color:white;margin-top:10px;">
Professional Movie Promotion Platform
</p>

</td>

</tr>

<tr>

<td style="padding:40px;">

<h2 style="color:#222;">
Hello {receiver_name},
</h2>

<p style="font-size:17px;color:#555;line-height:1.8;">

You have been officially invited to attend one of our
movie promotional events.

Please find the event details below.

</p>

<table
width="100%"
cellpadding="15"
style="
margin-top:25px;
background:#fafafa;
border:1px solid #eeeeee;
border-radius:10px;
">

<tr>
<td width="180"><b>🎤 Event</b></td>
<td>{event_name}</td>
</tr>

<tr>
<td><b>📍 Venue</b></td>
<td>{venue}</td>
</tr>

<tr>
<td><b>📅 Date</b></td>
<td>{event_date}</td>
</tr>

</table>

<div style="text-align:center;margin-top:40px;">

<a
href="http://127.0.0.1:5000"

style="
background:#FFD700;
color:black;
padding:15px 40px;
font-size:18px;
font-weight:bold;
text-decoration:none;
border-radius:8px;
">

Login to Cinema PR

</a>

</div>

<p style="margin-top:35px;color:#555;font-size:15px;line-height:1.8;">

Kindly login to your Cinema PR account and
Accept or Reject your invitation.

</p>

</td>

</tr>

<tr>

<td
style="
background:#1f1f1f;
padding:25px;
text-align:center;
">

<p style="color:white;margin:0;">
© 2026 Cinema PR Management System
</p>

<p style="color:#FFD700;margin-top:10px;">
Connecting Movies • Media • Influencers
</p>

</td>

</tr>

</table>

</td>

</tr>

</table>

</body>

</html>
"""

    try:

        message = MIMEMultipart("alternative")

        message["Subject"] = subject
        message["From"] = SENDER_EMAIL
        message["To"] = receiver_email

        message.attach(MIMEText(html, "html"))

        server = smtplib.SMTP("smtp.gmail.com", 587)

        server.starttls()

        server.login(SENDER_EMAIL, APP_PASSWORD)

        server.sendmail(
            SENDER_EMAIL,
            receiver_email,
            message.as_string()
        )

        server.quit()

        print("EMAIL SENT SUCCESSFULLY")

    except Exception as e:

        print("EMAIL ERROR:", e)