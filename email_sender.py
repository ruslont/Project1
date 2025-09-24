import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import EMAIL_SETTINGS, TEST_RECEIVER


def send_email(subject: str, body: str, receiver: str = TEST_RECEIVER):
    """
    Функция отправки email через SMTP
    """
    try:
        # Отправитель и получатель
        sender = EMAIL_SETTINGS["username"]

        # Подготовка письма
        msg = MIMEMultipart()
        msg["From"] = sender
        msg["To"] = receiver
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        # Подключение к SMTP серверу
        with smtplib.SMTP(EMAIL_SETTINGS["smtp_server"], EMAIL_SETTINGS["smtp_port"]) as server:
            server.starttls()
            server.login(sender, EMAIL_SETTINGS["password"])
            server.sendmail(sender, receiver, msg.as_string())

        print(f"✅ Письмо успешно отправлено: {subject}")
        return True

    except Exception as e:
        print(f"❌ Ошибка при отправке: {e}")
        return False
