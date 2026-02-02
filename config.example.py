"""
Конфигурация бота (пример).
Скопируйте этот файл в config.py и укажите ваш токен бота.
"""

import os
from pathlib import Path

# Токен бота (получите у @BotFather в Telegram)
# Для тестирования можно использовать переменную окружения или вставить напрямую
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# Путь к базе данных
BASE_DIR = Path(__file__).parent
DATABASE_PATH = BASE_DIR / "tasks.db"

