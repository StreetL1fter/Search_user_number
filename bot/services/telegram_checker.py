import aiohttp
import logging
from typing import Dict, Optional
from aiogram import Bot

logger = logging.getLogger(__name__)

class TelegramChecker:
    """Проверка наличия аккаунта в Telegram"""
    
    def __init__(self, bot_token: str):
        self.bot = Bot(token=bot_token)
    
    async def check_phone(self, phone: str) -> Dict:
        """
        Проверяет, зарегистрирован ли номер в Telegram
        """
        try:
            # Используем API Telegram для проверки номера
            # Пока что проверяем через поиск контакта
            result = await self.bot.get_chat(phone)
            
            return {
                'exists': True,
                'username': result.username if result.username else None,
                'first_name': result.first_name if result.first_name else None,
                'last_name': result.last_name if result.last_name else None,
                'type': result.type
            }
        except Exception as e:
            logger.info(f"Номер не найден в Telegram: {phone}")
            return {
                'exists': False,
                'error': str(e) if 'error' in str(e) else 'Не найден'
            }
    
    async def check_username(self, username: str) -> Dict:
        """
        Проверяет существование username в Telegram
        """
        try:
            # Ищем пользователя по username
            result = await self.bot.get_chat(f"@{username}")
            
            return {
                'exists': True,
                'user_id': result.id,
                'username': result.username,
                'first_name': result.first_name,
                'last_name': result.last_name
            }
        except:
            return {'exists': False}
    
    async def close(self):
        """Закрываем сессию"""
        await self.bot.session.close()