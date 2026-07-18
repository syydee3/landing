import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings
from app.core.logger import logger

def send_contact_emails(user_name: str, user_email: str, phone: str, comment: str):
    """
    Send a notify to owner and a copy to user
    """

    subject = "New appeal!"
    body = f"Name: {user_name}\nPhone: {phone}\nEmail: {user_email}\nComment:\n{comment}"

    msg = MIMEMultipart()
    msg['From'] = settings.SMTP_USER

    msg['To'] = settings.SMTP_USER
    msg['Cc'] = user_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    recipients = [settings.SMTP_USER, user_email]

    try:
        server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT)
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, recipients, msg.as_string())
        server.quit()
        logger.info(f"The email sent to the owner and the user {user_email}")
    except Exception as e:
        logger.error(f"Error while sending email: {str(e)}")
        raise e
