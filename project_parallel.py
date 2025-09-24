import asyncio
import aiohttp
import os
from log_manager import write_log

# Файл со списком тем писем
SUBJECTS_FILE = os.path.join(os.path.dirname(__file__), "subjects.txt")

# Cookie (клиент должен указать свой)
COOKIE = "ваш_cookie_сюда"


async def send_email(session, subject: str):
    """
    Функция отправки одного письма
    """
    url = "https://mail.ru/send"  # Как запросил клиент — через POST
    headers = {
        "Cookie": COOKIE,
        "User-Agent": "Mozilla/5.0",
    }

    data = {
        "to": "receiver@mail.ru",   # получатель
        "subject": subject,
        "body": f"Тестовое сообщение: {subject}",
    }

    try:
        async with session.post(url, headers=headers, data=data) as resp:
            status = resp.status
            write_log(f"Тема: {subject} | Статус: {status}")
            print(subject, status)
    except Exception as e:
        write_log(f"Тема: {subject} | Ошибка: {e}")
        print(subject, "ошибка:", e)


async def main():
    """
    Управление параллельной отправкой
    """
    if not os.path.exists(SUBJECTS_FILE):
        print("❌ Файл subjects.txt не найден.")
        return

    with open(SUBJECTS_FILE, encoding="utf-8") as f:
        subjects = [line.strip() for line in f if line.strip()]

    async with aiohttp.ClientSession() as session:
        tasks = [send_email(session, subj) for subj in subjects]
        await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
