from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.utils import timezone


# ==============================
# Welcome Email
# ==============================

def send_signup_email(user):
    subject = "🎉 Welcome to CodeSync"

    text_content = f"""
Hi {user.username},

Welcome to CodeSync!

Your account has been created successfully.

Username : {user.username}
Email    : {user.email}

You can now create coding rooms and collaborate in real-time.

Regards,

Yash Rajesh Srivastava
Founder & Full Stack Developer
CodeSync

© 2026 CodeSync. All Rights Reserved.
"""

    html_content = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
</head>

<body style="margin:0;padding:40px;background:#f4f7fb;font-family:'Times New Roman',Times,serif;">

<table width="100%" cellpadding="0" cellspacing="0">
<tr>
<td align="center">

<table width="650" cellpadding="0" cellspacing="0"
style="background:#ffffff;border-radius:12px;overflow:hidden;
box-shadow:0 5px 25px rgba(0,0,0,.08);">

<tr>
<td style="background:#0f172a;padding:30px;text-align:center;">

<h1 style="margin:0;color:white;">
🚀 CodeSync
</h1>

<p style="margin-top:10px;color:#cbd5e1;">
Build. Connect. Deploy.
</p>

</td>
</tr>

<tr>
<td style="padding:40px;">

<h2 style="margin-top:0;color:#2563eb;">
Welcome, {user.username}! 👋
</h2>

<p>
Your <b>CodeSync</b> account has been created successfully.
</p>

<table style="margin-top:25px;">
<tr>
<td><b>Username</b></td>
<td>&nbsp;&nbsp;{user.username}</td>
</tr>

<tr>
<td><b>Email</b></td>
<td>&nbsp;&nbsp;{user.email}</td>
</tr>
</table>

<p style="margin-top:30px;">
You're all set! Start creating coding rooms and collaborate with your team in real-time.
</p>

<hr style="margin:35px 0;">

<p style="color:#555;">
Regards,
</p>

<p style="margin:0;">
<b>Yash Rajesh Srivastava</b><br>
Founder & Full Stack Developer<br>
CodeSync
</p>

<p style="margin-top:30px;font-size:12px;color:#999;">
© 2026 CodeSync. All Rights Reserved.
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

    email = EmailMultiAlternatives(
        subject,
        text_content,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
    )

    email.attach_alternative(html_content, "text/html")
    email.send()


# ==============================
# Login Alert Email
# ==============================

def send_login_email(user):
    login_time = timezone.localtime().strftime("%d %b %Y, %I:%M %p")

    subject = "🔐 Successful Login to Your CodeSync Account"

    text_content = f"""
Hi {user.username},

A successful login to your CodeSync account was detected.

Username : {user.username}
Email    : {user.email}

Login Time:
{login_time}

If this was you, no action is required.

If this wasn't you, please change your password immediately.

Regards,

Yash Rajesh Srivastava
Founder & Full Stack Developer
CodeSync

© 2026 CodeSync. All Rights Reserved.
"""

    html_content = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
</head>

<body style="margin:0;padding:40px;background:#f4f7fb;font-family:'Times New Roman',Times,serif;">

<table width="100%" cellpadding="0" cellspacing="0">
<tr>
<td align="center">

<table width="650" cellpadding="0" cellspacing="0"
style="background:#ffffff;border-radius:12px;overflow:hidden;
box-shadow:0 5px 25px rgba(0,0,0,.08);">

<tr>
<td style="background:#16a34a;padding:30px;text-align:center;">

<h1 style="margin:0;color:white;">
🔐 Login Successful
</h1>

<p style="margin-top:10px;color:#dcfce7;">
Your CodeSync account was accessed.
</p>

</td>
</tr>

<tr>
<td style="padding:40px;">

<h2 style="margin-top:0;color:#16a34a;">
Hello, {user.username}
</h2>

<p>
A successful login to your <b>CodeSync</b> account was detected.
</p>

<table style="margin-top:20px;">

<tr>
<td><b>Username</b></td>
<td>&nbsp;&nbsp;{user.username}</td>
</tr>

<tr>
<td><b>Email</b></td>
<td>&nbsp;&nbsp;{user.email}</td>
</tr>

<tr>
<td><b>Login Time</b></td>
<td>&nbsp;&nbsp;{login_time}</td>
</tr>

</table>

<div style="
margin-top:30px;
padding:15px;
background:#ecfdf5;
border-left:5px solid #22c55e;
border-radius:6px;
">

If this login was made by you, you can safely ignore this email.

</div>

<div style="
margin-top:20px;
padding:15px;
background:#fef2f2;
border-left:5px solid #ef4444;
border-radius:6px;
">

If you don't recognize this login, please change your password immediately.

</div>

<hr style="margin:35px 0;">

<p style="color:#555;">
Regards,
</p>

<p style="margin:0;">
<b>Yash Rajesh Srivastava</b><br>
Founder & Full Stack Developer<br>
CodeSync
</p>

<p style="margin-top:30px;font-size:12px;color:#999;">
© 2026 CodeSync. All Rights Reserved.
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

    email = EmailMultiAlternatives(
        subject,
        text_content,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
    )

    email.attach_alternative(html_content, "text/html")
    email.send()

# ==============================
# Share by Email (file or code room)
# ==============================

from django.core.mail import get_connection
from django.utils.html import escape


def _share_email_html(*, code, link, title, details, sender_name, message, expiry_text, confirm_to=None):
    """Builds the HTML email. Every user-supplied value is escaped here."""
    code, link, title = escape(code), escape(link), escape(title)
    sender = escape(sender_name) if sender_name else "Someone"
    rows = "".join(
        f'<tr><td style="padding:4px 0;color:#7B6D64;font-size:13px;">{escape(k)}</td>'
        f'<td style="padding:4px 0 4px 16px;color:#2E2A27;font-size:13px;font-weight:600;">{escape(v)}</td></tr>'
        for k, v in details
    )
    message_block = ""
    if message:
        safe_msg = escape(message).replace("\n", "<br>")
        message_block = f"""
<div style="margin:22px 0 0;padding:14px 16px;background:#FFF8F2;border-left:4px solid #D7A86E;border-radius:6px;
            font-size:14px;color:#2E2A27;line-height:1.6;">
  <div style="font-size:11px;color:#7B6D64;text-transform:uppercase;letter-spacing:.06em;margin-bottom:6px;">Message from {sender}</div>
  {safe_msg}
</div>"""
    confirm_block = ""
    if confirm_to:
        confirm_block = f"""
<div style="margin:0 0 22px;padding:12px 14px;background:#EEF6EE;border-radius:8px;font-size:13px;color:#2E2A27;">
  ✅ <b>Confirmation of your sending.</b> This is a copy of the email sent to: {escape(", ".join(confirm_to))}
</div>"""

    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head>
<body style="margin:0;padding:32px 12px;background:#F3EBE3;font-family:'Times New Roman',Times,serif;">
<table width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table width="560" cellpadding="0" cellspacing="0"
       style="max-width:560px;width:100%;background:#FFFFFF;border-radius:14px;overflow:hidden;border:1px solid #F0E3D5;">

  <tr><td style="padding:26px 30px 18px;text-align:center;border-bottom:1px solid #F0E3D5;">
    <div style="font-size:22px;font-weight:800;color:#B97A57;">&#9889; CodeSync</div>
  </td></tr>

  <tr><td style="padding:28px 30px 8px;text-align:center;">
    {confirm_block}
    <div style="font-size:15px;color:#2E2A27;line-height:1.6;">
      <b>{sender}</b> shared {title} with you on CodeSync.
    </div>

    <div style="margin:22px auto 6px;font-size:11px;color:#7B6D64;text-transform:uppercase;letter-spacing:.08em;">Your code</div>
    <div style="display:inline-block;padding:12px 26px;background:#FFF8F2;border:1px dashed #D7A86E;border-radius:10px;
                font-family:'Times New Roman',Times,serif;font-size:30px;font-weight:700;letter-spacing:4px;color:#B97A57;">
      {code}
    </div>

    <div style="margin:24px 0 8px;">
      <a href="{link}" style="display:inline-block;padding:13px 34px;background:#D7A86E;color:#FFFFFF;
                              text-decoration:none;border-radius:8px;font-weight:700;font-size:15px;">Open now</a>
    </div>
    <div style="font-size:12px;"><a href="{link}" style="color:#B97A57;">{link}</a></div>
  </td></tr>

  <tr><td style="padding:16px 30px 0;">
    <table cellpadding="0" cellspacing="0" style="margin:0 auto;">{rows}</table>
    {message_block}
  </td></tr>

  <tr><td style="padding:22px 30px 26px;text-align:center;">
    <div style="font-size:12.5px;color:#7B6D64;">{escape(expiry_text)}</div>
    <div style="font-size:12px;color:#7B6D64;margin-top:6px;">
      Or go to the CodeSync home page, choose <b>Open</b> and type the code.
    </div>
  </td></tr>

  <tr><td style="padding:16px 30px;background:#FFF8F2;text-align:center;font-size:11.5px;color:#7B6D64;border-top:1px solid #F0E3D5;">
    Developed with &#10084;&#65039; by <b style="color:#B97A57;">Yash R. Srivastava</b><br>
    You got this because someone typed your address on CodeSync. If you weren't expecting it, you can ignore it.
  </td></tr>

</table>
</td></tr></table>
</body></html>"""


def send_share_email(*, recipients, code, link, title, details, sender_name="",
                     message="", expiry_text="", reply_to=None, confirm_to_email=None):
    """
    Sends one email per recipient (so they don't see each other's addresses),
    plus an optional confirmation copy to the sender. Reuses one SMTP connection.
    """
    sender = sender_name or "Someone"
    subject = f"{sender} shared {title} with you · code {code}"
    lines = [f"{sender} shared {title} with you on CodeSync.", "", f"Code: {code}", f"Open: {link}", ""]
    lines += [f"{k}: {v}" for k, v in details]
    if message:
        lines += ["", f"Message from {sender}:", message]
    lines += ["", expiry_text, "", "Developed by Yash R. Srivastava · CodeSync"]
    text = "\n".join(lines)

    common = dict(code=code, link=link, title=title, details=details,
                  sender_name=sender_name, message=message, expiry_text=expiry_text)
    html = _share_email_html(**common)

    connection = get_connection()
    messages = []
    for to in recipients:
        m = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [to],
                                   reply_to=reply_to or None, connection=connection)
        m.attach_alternative(html, "text/html")
        messages.append(m)

    if confirm_to_email:
        m = EmailMultiAlternatives(f"Confirmation · you shared code {code}",
                                   f"Sent to: {', '.join(recipients)}\n\n{text}",
                                   settings.DEFAULT_FROM_EMAIL, [confirm_to_email], connection=connection)
        m.attach_alternative(_share_email_html(**common, confirm_to=recipients), "text/html")
        messages.append(m)

    connection.send_messages(messages)