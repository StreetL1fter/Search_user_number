import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Управление базой данных"""
    
    def __init__(self, db_path: str = "database/osint.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Инициализация таблиц"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS searches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    phone TEXT NOT NULL,
                    result TEXT NOT NULL,
                    search_date TEXT NOT NULL,
                    UNIQUE(user_id, phone, search_date)
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    first_seen TEXT,
                    last_seen TEXT,
                    searches_count INTEGER DEFAULT 0
                )
            """)
            
            conn.commit()
    
    def save_search_result(self, user_id: int, phone: str, result: Dict):
        """Сохранение результата поиска"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Сохраняем результат
                cursor.execute("""
                    INSERT OR REPLACE INTO searches 
                    (user_id, phone, result, search_date)
                    VALUES (?, ?, ?, ?)
                """, (
                    user_id,
                    phone,
                    json.dumps(result, ensure_ascii=False),
                    datetime.now().isoformat()
                ))
                
                # Обновляем статистику пользователя
                cursor.execute("""
                    INSERT OR REPLACE INTO users 
                    (user_id, first_seen, last_seen, searches_count)
                    VALUES (?, ?, ?, 
                        COALESCE((SELECT searches_count + 1 FROM users WHERE user_id = ?), 1))
                """, (user_id, datetime.now().isoformat(), datetime.now().isoformat(), user_id))
                
                conn.commit()
                logger.info(f"Сохранен поиск для пользователя {user_id}")
                
        except Exception as e:
            logger.error(f"Ошибка сохранения в БД: {e}")
    
    def get_user_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Получение истории поисков пользователя"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT phone, result, search_date
                    FROM searches
                    WHERE user_id = ?
                    ORDER BY search_date DESC
                    LIMIT ?
                """, (user_id, limit))
                
                rows = cursor.fetchall()
                return [
                    {
                        'phone': row[0],
                        'result': json.loads(row[1]),
                        'search_date': row[2]
                    }
                    for row in rows
                ]
        except Exception as e:
            logger.error(f"Ошибка получения истории: {e}")
            return []