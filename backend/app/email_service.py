# Why: the only file that knows how to send email. Swap Gmail for another
# provider later by changing just this file.
import smtplib
import ssl
from email.message import EmailMessage

from app.config import settings


def send_otp_email(to_email: str, otp: str) -> None:
    # Dev shortcut: if Gmail is not configured yet, print the OTP so you can keep testing.
    if not settings.smtp_user or not settings.smtp_password:
        if settings.dev_print_otp:
            print(f"\n[DEV ONLY] OTP for {to_email}: {otp}\n", flush=True)
            return
        raise RuntimeError("SMTP is not configured")

    msg = EmailMessage()
    msg["Subject"] = "Your VoiceBeyond login code"
    msg["From"] = settings.smtp_from or settings.smtp_user
    msg["To"] = to_email
    msg.set_content(
        f"Your VoiceBeyond login code is: {otp}\n\n"
        f"It expires in {settings.otp_expire_minutes} minutes.\n"
        "If you did not request this code, you can ignore this email."
    )

    server = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30)
    try:
        # Port 587 + STARTTLS: connect plain, then upgrade to an encrypted connection.
        server.starttls(context=ssl.create_default_context())
        server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)  # if this line finishes, the email has been handed to Gmail
    finally:
        # Closing the connection politely can fail AFTER a successful send.
        # That must not count as "email failed", so errors here are ignored.
        try:
            server.quit()
        except Exception:
            server.close()