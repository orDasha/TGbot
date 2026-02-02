"""
Модуль для работы с базой данных SQLite3.
Создает таблицу tasks и предоставляет функции для работы с задачами.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional
from config import DATABASE_PATH


def init_database():
    """
    Инициализирует базу данных.
    Создает таблицу tasks, если её ещё нет.
    """
    # Создаем директорию для БД, если её нет
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Подключаемся к базе данных
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Создаем таблицу tasks, если её нет
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            user TEXT NOT NULL,
            created_at TEXT NOT NULL,
            task_type TEXT NOT NULL DEFAULT 'Public'
        )
    """)
    
    # Добавляем колонку task_type, если её нет (для существующих баз данных)
    try:
        cursor.execute("ALTER TABLE tasks ADD COLUMN task_type TEXT NOT NULL DEFAULT 'Public'")
        conn.commit()
    except sqlite3.OperationalError:
        # Колонка уже существует, игнорируем ошибку
        pass
    
    # Сохраняем изменения и закрываем соединение
    conn.commit()
    conn.close()


def add_task(text: str, user: str) -> int:
    """
    Добавляет новую задачу в базу данных.
    
    Args:
        text: Текст задачи (если начинается с !, то задача Private)
        user: Имя пользователя (username или first_name)
    
    Returns:
        ID созданной задачи
    """
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Определяем тип задачи: если начинается с !, то Private, иначе Public
    if text.startswith('!'):
        task_type = 'Private'
        # Убираем ! из начала текста при сохранении
        task_text = text[1:].strip()
    else:
        task_type = 'Public'
        task_text = text
    
    # Получаем текущее время
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Вставляем задачу в базу
    cursor.execute(
        "INSERT INTO tasks (text, user, created_at, task_type) VALUES (?, ?, ?, ?)",
        (task_text, user, created_at, task_type)
    )
    
    # Получаем ID созданной задачи
    task_id = cursor.lastrowid
    
    # Сохраняем изменения и закрываем соединение
    conn.commit()
    conn.close()
    
    return task_id


def get_all_tasks() -> List[Tuple[int, str, str, str, str]]:
    """
    Получает все задачи из базы данных.
    
    Returns:
        Список кортежей: (id, text, user, created_at, task_type)
    """
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Получаем все задачи, отсортированные по дате создания (новые первыми)
    cursor.execute("SELECT id, text, user, created_at, task_type FROM tasks ORDER BY created_at DESC")
    tasks = cursor.fetchall()
    
    conn.close()
    
    return tasks


def get_tasks_count() -> int:
    """
    Возвращает общее количество задач в базе.
    
    Returns:
        Количество задач
    """
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM tasks")
    count = cursor.fetchone()[0]
    
    conn.close()
    
    return count

