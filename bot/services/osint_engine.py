import logging
import asyncio
from typing import Dict, List, Optional
from datetime import datetime

from .phone_parser import PhoneParser
from .telegram_checker import TelegramChecker
from .vk_checker import VKChecker
from .social_checker import SocialChecker

logger = logging.getLogger(__name__)

class OSINTEngine:
    """Главный движок OSINT поиска"""
    
    def __init__(self, bot_token: str = None, vk_token: str = None):
        self.phone_parser = PhoneParser()
        self.telegram_checker = TelegramChecker(bot_token) if bot_token else None
        self.vk_checker = VKChecker(vk_token) if vk_token else None
        self.social_checker = SocialChecker()
    
    async def search_by_phone(self, phone: str) -> Dict:
        """
        Полный поиск по номеру телефона
        """
        # Парсим номер
        phone_info = self.phone_parser.parse_phone(phone)
        if 'error' in phone_info:
            return {'error': phone_info['error']}
        
        result = {
            'phone': phone_info,
            'search_time': datetime.now().isoformat(),
            'results': {}
        }
        
        # Собираем задачи для параллельного поиска
        tasks = []
        
        # Проверка в Telegram
        if self.telegram_checker:
            tasks.append(
                ('telegram', self.telegram_checker.check_phone(phone_info['e164']))
            )
        
        # Проверка в ВК
        if self.vk_checker:
            tasks.append(
                ('vk', self.vk_checker.search_by_phone(phone_info['e164']))
            )
        
        # Проверка в других соцсетях
        tasks.append(
            ('social', self.social_checker.check_all(phone_info['e164']))
        )
        
        # Параллельное выполнение
        for service, task in tasks:
            try:
                result['results'][service] = await task
            except Exception as e:
                logger.error(f"Ошибка при поиске в {service}: {e}")
                result['results'][service] = {'error': str(e)}
        
        # Статистика
        result['stats'] = self._calculate_stats(result['results'])
        
        return result
    
    def _calculate_stats(self, results: Dict) -> Dict:
        """Подсчет статистики найденных аккаунтов"""
        total = 0
        found = 0
        
        for service, data in results.items():
            if isinstance(data, dict):
                total += 1
                if data.get('exists') or data.get('found') or data.get('success'):
                    found += 1
        
        return {
            'total_services': total,
            'found_services': found,
            'success_rate': (found / total * 100) if total > 0 else 0
        }
    
    async def search_by_username(self, username: str) -> Dict:
        """
        Поиск по username в разных соцсетях
        """
        result = {
            'username': username,
            'search_time': datetime.now().isoformat(),
            'results': {}
        }
        
        # Поиск в Telegram
        if self.telegram_checker:
            result['results']['telegram'] = await self.telegram_checker.check_username(username)
        
        # Поиск в других соцсетях
        result['results']['instagram'] = await self.social_checker.check_instagram(username)
        result['results']['facebook'] = await self.social_checker.check_facebook(username)
        
        return result