import winreg
import os
import time
import re

CHECK_INTERVAL = 60 # 1 минута интервал проверки
CHECK_DURATION = 5  # 5 минут кол-во минут отслеживает загрузку

def get_steam_path():
    """
    Получаем путь установки Steam из реестра Windows,
    чтобы не привязываться к конкретному месту установки лаунчера
    """
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Valve\Steam"
        )
        steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
        return steam_path

    except Exception:
        # Если Steam не найден в реестре
        return None

def parse_download_info(log_path):
    """
    Читает лог Steam и пытается определить:
    какая игра скачивается,
    текущую скорость загрузки
    статус (загрузка/пауза)
    """
    if not os.path.exists(log_path):
        return None, None, "Steam log not found"

    last_modified = os.path.getmtime(log_path)
    if time.time() - last_modified > 120:
        return None, None, "Steam is not running"

    game_name = None
    speed = None
    status = "Unknown"

    # Читаем только последние строки лога,
    # чтобы не обрабатывать файл полностью
    with open(log_path, "r", encoding="utf-8", errors="ignore") as file:
        lines = file.readlines()[-200:]

        # Двигаемся с конца (самая актуальная информация)
        for line in reversed(lines):

            # Пытаемся определить название игры
            if "Downloading" in line and not game_name:
                game_name = line.strip()

            # Проверяем не стоит ли на паузе
            if "paused" in line.lower():
                status = "Paused"
                break

            # Ищем скорость загрузки (MB/s, KB/s)
            speed_match = re.search(r"([0-9.]+)\s*(MB/s|KB/s)", line)
            if speed_match:
                speed = speed_match.group(0)
                status = "Downloading"
                break

    return game_name, speed, status

def main():
    # Получаем путь Steam
    steam_path = get_steam_path()
    if not steam_path:
        print("Steam not found in registry")
        return

    # Путь к логу загрузок Steam
    log_path = os.path.join(steam_path, "logs", "content_log.txt")

    print("Steam download monitor started...\n")

    # Запускаем мониторинг на 5 минут
    for minute in range(CHECK_DURATION):
        game, speed, status = parse_download_info(log_path)

        print(f"[Minute {minute + 1}]")
        print(f"Status: {status}")
        print(f"Game: {game if game else 'Unknown'}")
        print(f"Speed: {speed if speed else '0 MB/s'}")
        print("-" * 40)

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
