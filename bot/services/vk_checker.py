import aiohttp
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class VKChecker:
    """Проверка наличия аккаунта ВКонтакте"""
    
    def __init__(self, vk_token: Optional[str] = None):
        self.token = vk_token
        self.base_url = "https://api.vk.com/method/"
        self.api_version = "5.131"
    
    async def search_by_phone(self, phone: str) -> Dict:
        """
        Поиск пользователя ВК по номеру телефона
        """
        try:
            # Очищаем номер
            clean_phone = ''.join(filter(str.isdigit, phone))
            
            # Поиск через API ВК (требуется токен)
            if not self.token:
                return {'error': 'Токен ВК не настроен'}
            
            params = {
                'q': clean_phone,
                'fields': 'id,first_name,last_name,photo_50,online,last_seen,country,city',
                'v': self.api_version,
                'access_token': self.token
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}users.search",
                    params=params
                ) as response:
                    data = await response.json()
                    
                    if 'response' in data and data['response']['count'] > 0:
                        user = data['response']['items'][0]
                        return {
                            'exists': True,
                            'id': user['id'],
                            'first_name': user.get('first_name'),
                            'last_name': user.get('last_name'),
                            'online': user.get('online', False),
                            'last_seen': user.get('last_seen', {}).get('time'),
                            'country': user.get('country', {}).get('title'),
                            'city': user.get('city', {}).get('title'),
                            'photo': user.get('photo_50'),
                            'profile_url': f"https://vk.com/id{user['id']}"
                        }
                    else:
                        return {'exists': False}
        except Exception as e:
            logger.error(f"Ошибка поиска в ВК: {e}")
            return {'error': str(e)}
    
    async def search_by_url(self, url: str) -> Dict:
        """
        Поиск по ссылке на профиль ВК
        """
        try:
            # Извлекаем ID из URL
            import re
            match = re.search(r'id(\d+)', url)
            if not match:
                return {'error': 'Неверный URL'}
            
            user_id = match.group(1)
            
            params = {
                'user_ids': user_id,
                'fields': 'first_name,last_name,photo_50,online,last_seen,country,city',
                'v': self.api_version,
                'access_token': self.token
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}users.get",
                    params=params
                ) as response:
                    data = await response.json()
                    
                    if 'response' in data and data['response']:
                        user = data['response'][0]
                        return {
                            'exists': True,
                            'id': user['id'],
                            'first_name': user.get('first_name'),
                            'last_name': user.get('last_name'),
                            'online': user.get('online', False),
                            'profile_url': f"https://vk.com/id{user['id']}"
                        }
                    else:
                        return {'exists': False}
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            return {'error': str(e)}