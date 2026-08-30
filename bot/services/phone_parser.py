import phonenumbers
from phonenumbers import carrier, geocoder, timezone
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class PhoneParser:
    """Парсер и валидатор номеров телефонов"""
    
    @staticmethod
    def parse_phone(phone_number: str) -> Dict:
        """
        Парсит номер телефона и возвращает информацию
        """
        try:
            # Очищаем номер от лишних символов
            clean_number = ''.join(filter(str.isdigit, phone_number))
            
            # Проверяем формат
            if not clean_number.startswith('7') and not clean_number.startswith('8'):
                clean_number = '7' + clean_number
            
            # Парсим номер
            parsed = phonenumbers.parse(clean_number, None)
            
            if not phonenumbers.is_valid_number(parsed):
                return {'error': 'Неверный формат номера'}
            
            return {
                'country': geocoder.description_for_number(parsed, 'ru'),
                'operator': carrier.name_for_number(parsed, 'ru'),
                'timezone': timezone.time_zones_for_number(parsed),
                'is_valid': True,
                'international': phonenumbers.format_number(
                    parsed, 
                    phonenumbers.PhoneNumberFormat.INTERNATIONAL
                ),
                'national': phonenumbers.format_number(
                    parsed,
                    phonenumbers.PhoneNumberFormat.NATIONAL
                ),
                'e164': phonenumbers.format_number(
                    parsed,
                    phonenumbers.PhoneNumberFormat.E164
                )
            }
        except Exception as e:
            logger.error(f"Ошибка парсинга номера: {e}")
            return {'error': str(e)}