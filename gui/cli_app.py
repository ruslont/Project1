import os
import subprocess

LOGS_DIR = "../logs"

def list_logs():
    logs = [f for f in os.listdir(LOGS_DIR) if f.endswith(".log")]
    for idx, log in enumerate(logs, start=1):
        print(f"{idx}. {log}")
    return logs

def view_log():
    logs = list_logs()
    choice = input("Введите номер лога для просмотра: ")
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(logs):
            log_path = os.path.join(LOGS_DIR, logs[idx])
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                print("\n--- Содержимое ---")
                print(f.read())
                print("--- Конец файла ---")
        else:
            print("❌ Неверный номер.")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def send_test_email():
    # Запуск параллельного скрипта
    subprocess.run(["python3", "../project_parallel.py"])

def main():
    while True:
        print("\n=== Меню Project CLI ===")
        print("1. Отправить тестовое письмо")
        print("2. Просмотреть логи")
        print("3. Выход")
        choice = input("Выберите пункт (1-3): ")

        if choice == "1":
            send_test_email()
            print("✅ Тестовое письмо отправлено. Результат сохранён в ../logs/cli_send_email.log")
        elif choice == "2":
            view_log()
        elif choice == "3":
            print("👋 Завершение работы.")
            break
        else:
            print("❌ Неверный выбор. Введите 1-3.")

if __name__ == "__main__":
    main()
