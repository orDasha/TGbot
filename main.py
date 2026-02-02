"""
Главный файл бота.
Точка входа в приложение.
Здесь запускается бот и подключаются все обработчики.
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# Импортируем конфигурацию и обработчики
from config import BOT_TOKEN
from handlers import router
from database import init_database

# Настраиваем логирование (чтобы видеть, что происходит)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """
    Главная функция.
    Инициализирует бота и запускает его.
    """
    # Проверяем, что токен установлен
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ Ошибка: не установлен BOT_TOKEN!")
        logger.error("Установите токен через переменную окружения BOT_TOKEN или измените config.py")
        return
    
    # Инициализируем базу данных
    logger.info("Инициализация базы данных...")
    init_database()
    logger.info("База данных готова!")
    
    # Создаем объекты бота и диспетчера
    # В aiogram 3.7.0+ parse_mode передается через DefaultBotProperties
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Подключаем роутер с обработчиками
    dp.include_router(router)
    
    logger.info("Бот запущен! Нажмите Ctrl+C для остановки.")
    logger.info("Роутер с обработчиками подключен")
    
    try:
        # Запускаем бота (пропускаем накопленные обновления)
        await dp.start_polling(bot, skip_updates=True)
    except KeyboardInterrupt:
        logger.info("Остановка бота...")
    finally:
        # Закрываем сессию бота
        await bot.session.close()


if __name__ == "__main__":
    # Запускаем бота
    asyncio.run(main())

