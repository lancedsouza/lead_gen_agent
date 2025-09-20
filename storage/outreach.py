import os
from twilio.rest import Client
from urllib.parse import quote_plus

twilio_client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

TWIML_SERVER_BASE_URL = os.getenv("TWIML_SERVER_BASE_URL", "http://localhost:5000/twiml")

def make_call(to_number, script_text):
    # Encode the script text to be safely passed in URL
    encoded_script = quote_plus(script_text)
    message_url = f"{TWIML_SERVER_BASE_URL}?script={encoded_script}"

    call = twilio_client.calls.create(
        to=to_number,
        from_=TWILIO_PHONE_NUMBER,
        url=message_url
    )
    return call.sid

def send_email(to_email, subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = os.getenv("EMAIL_HOST_USER")
    msg['To'] = to_email

    with smtplib.SMTP(os.getenv("EMAIL_HOST"), int(os.getenv("EMAIL_PORT"))) as server:
        server.starttls()
        server.login(os.getenv("EMAIL_HOST_USER"), os.getenv("EMAIL_HOST_PASSWORD"))
        server.sendmail(msg['From'], [to_email], msg.as_string())
