"""
Обработчики команд бота.
Здесь обрабатываются все команды от пользователей.
"""

import csv
import io
from datetime import datetime
from aiogram import Router
from aiogram.types import Message, BufferedInputFile
from aiogram.filters import Command
from database import add_task, get_all_tasks, get_tasks_count

# Создаем роутер для обработчиков
router = Router()

# Логирование для отладки
import logging
logger = logging.getLogger(__name__)


@router.message(Command("start"))
async def cmd_start(message: Message):
    """
    Обработчик команды /start.
    Приветствует пользователя и показывает доступные команды.
    """
    # Логируем получение команды для отладки
    logger.info(f"Получена команда /start от пользователя {message.from_user.id}")
    
    welcome_text = (
        "👋 Привет! Я бот для командной работы.\n\n"
        "Доступные команды:\n"
        "/add текст задачи - добавить задачу\n"
        "/list - показать все задачи\n"
        "/list_csv - получить список задач в формате CSV\n\n"
        "Начните с команды /add для добавления первой задачи!"
    )
    await message.answer(welcome_text)
    logger.info("Приветственное сообщение отправлено")


@router.message(Command("add"))
async def cmd_add(message: Message):
    """
    Обработчик команды /add.
    Добавляет задачу в базу данных.
    
    Использование: /add Купить молоко
    """
    # Получаем текст команды (всё после "/add ")
    command_text = message.text or ""
    task_text = command_text.replace("/add", "").strip()
    
    # Проверяем, что текст задачи не пустой
    if not task_text:
        await message.answer(
            "❌ Ошибка: укажите текст задачи.\n\n"
            "Пример: /add Купить молоко"
        )
        return
    
    # Получаем имя пользователя
    user_name = message.from_user.username or message.from_user.first_name or "Неизвестный"
    
    try:
        # Определяем тип задачи для отображения
        task_type = "Private" if task_text.startswith('!') else "Public"
        
        # Добавляем задачу в базу данных
        task_id = add_task(task_text, user_name)
        
        await message.answer(
            f"✅ Задача добавлена!\n\n"
            f"ID: {task_id}\n"
            f"Текст: {task_text}\n"
            f"Тип: {task_type}\n"
            f"Автор: {user_name}"
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка при добавлении задачи: {e}")


@router.message(Command("list"))
async def cmd_list(message: Message):
    """
    Обработчик команды /list.
    Выводит список всех задач.
    """
    try:
        # Получаем все задачи из базы
        tasks = get_all_tasks()
        
        # Проверяем, есть ли задачи
        if not tasks:
            await message.answer("📝 Список задач пуст. Добавьте первую задачу командой /add")
            return
        
        # Формируем текст сообщения
        tasks_text = f"📋 Всего задач: {len(tasks)}\n\n"
        
        # Добавляем каждую задачу в список
        for task in tasks:
            # Обрабатываем как старый формат (4 элемента), так и новый (5 элементов)
            if len(task) == 5:
                task_id, text, user, created_at, task_type = task
            else:
                task_id, text, user, created_at = task
                task_type = "Public"  # По умолчанию для старых записей
            
            # Добавляем иконку типа задачи
            type_icon = "🔒" if task_type == "Private" else "🌐"
            tasks_text += (
                f"🔹 ID: {task_id} {type_icon} [{task_type}]\n"
                f"   Текст: {text}\n"
                f"   Автор: {user}\n"
                f"   Дата: {created_at}\n\n"
            )
        
        # Отправляем сообщение (Telegram ограничивает длину сообщения до 4096 символов)
        if len(tasks_text) > 4000:
            # Если сообщение слишком длинное, отправляем первую часть
            await message.answer(tasks_text[:4000] + "\n\n... (сообщение обрезано, используйте /list_csv для полного списка)")
        else:
            await message.answer(tasks_text)
            
    except Exception as e:
        await message.answer(f"❌ Ошибка при получении списка задач: {e}")


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message):
    """
    Обработчик команды /list_csv.
    Отправляет CSV-файл со всеми задачами.
    """
    try:
        # Получаем все задачи из базы
        tasks = get_all_tasks()
        
        # Проверяем, есть ли задачи
        if not tasks:
            await message.answer("📝 Список задач пуст. Добавьте первую задачу командой /add")
            return
        
        # Создаем CSV в памяти
        csv_buffer = io.StringIO()
        csv_writer = csv.writer(csv_buffer)
        
        # Записываем заголовки
        csv_writer.writerow(["ID", "Текст", "Тип", "Автор", "Дата создания"])
        
        # Записываем все задачи
        for task in tasks:
            # Обрабатываем как старый формат (4 элемента), так и новый (5 элементов)
            if len(task) == 5:
                task_id, text, user, created_at, task_type = task
            else:
                task_id, text, user, created_at = task
                task_type = "Public"  # По умолчанию для старых записей
            csv_writer.writerow([task_id, text, task_type, user, created_at])
        
        # Получаем содержимое CSV как байты
        csv_bytes = csv_buffer.getvalue().encode('utf-8-sig')  # utf-8-sig для правильного отображения в Excel
        
        # Создаем имя файла
        filename = f"tasks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # Создаем файл для отправки через BufferedInputFile (aiogram 3.x)
        csv_file = BufferedInputFile(
            file=csv_bytes,
            filename=filename
        )
        
        # Отправляем файл пользователю
        await message.answer_document(
            document=csv_file,
            caption=f"📊 Список задач ({len(tasks)} шт.)"
        )
        
    except Exception as e:
        await message.answer(f"❌ Ошибка при создании CSV-файла: {e}")

