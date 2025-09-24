import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import asyncio
import aiohttp
import json
import os
from datetime import datetime

CONFIG_FILE = "../config.json"
SUBJECTS_FILE = "../subjects.txt"
LOGS_DIR = "../logs"

# Загрузка конфигурации
def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {"cookie": "your-session-id", "proxy": None}
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

config = load_config()

# Функция отправки email
async def send_email(subject, body):
    url = "https://httpbin.org/post"  # Для теста
    data = {"subject": subject, "body": body}
    headers = {"Cookie": f"sessionid={config.get('cookie', '')}"}

    proxy = config.get("proxy")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=data, headers=headers, proxy=proxy, timeout=10) as resp:
                text = await resp.text()

                # Сохранение лога
                os.makedirs(LOGS_DIR, exist_ok=True)
                safe_name = subject.replace(" ", "_")
                log_file = os.path.join(LOGS_DIR, f"{safe_name}.log")
                with open(log_file, "w", encoding="utf-8") as f:
                    f.write(text)

                return resp.status
    except Exception as e:
        return str(e)

# GUI класс
class EmailApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Project Send - GUI")
        self.root.geometry("700x500")

        # Выбор темы
        tk.Label(root, text="Выберите тему:", font=("Arial", 12, "bold")).pack(pady=5)
        self.subjects = self.load_subjects()
        self.subject_var = tk.StringVar()
        self.subject_combo = ttk.Combobox(root, textvariable=self.subject_var, values=self.subjects, width=50)
        self.subject_combo.pack(pady=5)

        # Текст письма
        tk.Label(root, text="Текст сообщения:", font=("Arial", 12, "bold")).pack(pady=5)
        self.body_text = scrolledtext.ScrolledText(root, width=80, height=10)
        self.body_text.pack(pady=5)

        # Кнопки
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        self.send_btn = tk.Button(button_frame, text="✉️ Отправить", command=self.send_email_ui, bg="#4CAF50", fg="white", width=15)
        self.send_btn.grid(row=0, column=0, padx=5)

        self.logs_btn = tk.Button(button_frame, text="📂 Открыть логи", command=self.show_logs, bg="#2196F3", fg="white", width=20)
        self.logs_btn.grid(row=0, column=1, padx=5)

        self.quit_btn = tk.Button(button_frame, text="❌ Выход", command=root.quit, bg="#f44336", fg="white", width=15)
        self.quit_btn.grid(row=0, column=2, padx=5)

        # Окно статуса
        tk.Label(root, text="Статус:", font=("Arial", 12, "bold")).pack(pady=5)
        self.status_box = scrolledtext.ScrolledText(root, width=80, height=8, state="disabled")
        self.status_box.pack(pady=5)

    def load_subjects(self):
        if not os.path.exists(SUBJECTS_FILE):
            return ["Тема 1", "Тема 2", "Тема 3"]
        with open(SUBJECTS_FILE, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]

    def log_status(self, message):
        self.status_box.config(state="normal")
        self.status_box.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {message}\n")
        self.status_box.config(state="disabled")
        self.status_box.yview(tk.END)

    def send_email_ui(self):
        subject = self.subject_var.get()
        body = self.body_text.get("1.0", tk.END).strip()

        if not subject or not body:
            messagebox.showwarning("Ошибка", "Пожалуйста, введите тему и текст сообщения!")
            return

        self.log_status(f"Отправляется: {subject}...")

        asyncio.run(self.run_send(subject, body))

    async def run_send(self, subject, body):
        status = await send_email(subject, body)
        self.log_status(f"{subject} отправлено. Статус: {status}")

    def show_logs(self):
        if not os.path.exists(LOGS_DIR):
            messagebox.showinfo("Логи", "Логи отсутствуют!")
            return

        logs = os.listdir(LOGS_DIR)
        if not logs:
            messagebox.showinfo("Логи", "Логи отсутствуют!")
            return

        top = tk.Toplevel(self.root)
        top.title("Логи")
        top.geometry("600x400")

        log_list = tk.Listbox(top, width=80, height=20)
        log_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        for log in logs:
            log_list.insert(tk.END, log)

        def open_log(event):
            selected = log_list.get(log_list.curselection())
            with open(os.path.join(LOGS_DIR, selected), "r", encoding="utf-8") as f:
                content = f.read()

            log_win = tk.Toplevel(top)
            log_win.title(selected)
            log_text = scrolledtext.ScrolledText(log_win, width=80, height=20)
            log_text.pack(fill=tk.BOTH, expand=True)
            log_text.insert(tk.END, content)

        log_list.bind("<Double-1>", open_log)


if __name__ == "__main__":
    root = tk.Tk()
    app = EmailApp(root)
    root.mainloop()
