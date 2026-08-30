import logging
from typing import Dict
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from aiogram.enums import ParseMode
import os

from bot.services.osint_engine import OSINTEngine
from bot.keyboards.osint import get_osint_keyboard, get_result_keyboard
from database.db_manager import DatabaseManager

logger = logging.getLogger(__name__)
router = Router()

# Состояния FSM
class OSINTStates(StatesGroup):
    waiting_for_phone = State()
    waiting_for_username = State()
    waiting_for_vk_url = State()

# Инициализация движка
osint_engine = OSINTEngine(
    bot_token=os.getenv('BOT_TOKEN'),
    vk_token=os.getenv('VK_TOKEN')
)

# База данных
db = DatabaseManager()


@router.message(Command("osint"))
async def cmd_osint(message: Message, state: FSMContext):
    """Главная команда для OSINT"""
    text = (
        "🔍 <b>OSINT поиск по номеру телефона</b>\n\n"
        "Я могу найти информацию о человеке по номеру телефона:\n"
        "• 📱 Telegram аккаунт\n"
        "• 👤 ВКонтакте профиль\n"
        "• 🌐 Другие соцсети\n"
        "• 📊 Информация о номере\n\n"
        "📌 <i>Введите номер телефона в формате:</i>\n"
        "<code>+79991234567</code> или <code>89991234567</code>"
    )
    
    await message.answer(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=get_osint_keyboard()
    )
    await state.set_state(OSINTStates.waiting_for_phone)


@router.message(OSINTStates.waiting_for_phone, F.text)
async def process_phone(message: Message, state: FSMContext):
    """Обработка номера телефона"""
    phone = message.text.strip()
    
    # Отправляем сообщение о поиске
    loading_msg = await message.answer(
        "🔍 <b>Идет поиск...</b>\n"
        "Пожалуйста, подождите, это может занять до 10 секунд",
        parse_mode=ParseMode.HTML
    )
    
    try:
        # Выполняем поиск
        result = await osint_engine.search_by_phone(phone)
        
        if 'error' in result:
            await loading_msg.edit_text(
                f"❌ <b>Ошибка:</b> {result['error']}",
                parse_mode=ParseMode.HTML
            )
            await state.clear()
            return
        
        # Сохраняем результат в БД
        user_id = message.from_user.id
        db.save_search_result(user_id, phone, result)
        
        # Формируем отчет
        report = format_osint_report(result)
        
        # Отправляем результат
        await loading_msg.edit_text(
            report,
            parse_mode=ParseMode.HTML,
            reply_markup=get_result_keyboard(),
            disable_web_page_preview=True
        )
        
    except Exception as e:
        logger.error(f"Ошибка в OSINT: {e}")
        await loading_msg.edit_text(
            f"❌ <b>Произошла ошибка:</b>\n{str(e)}",
            parse_mode=ParseMode.HTML
        )
    
    await state.clear()


def format_osint_report(result: Dict) -> str:
    """Форматирование отчета для вывода"""
    phone_info = result['phone']
    results = result['results']
    stats = result['stats']
    
    report = (
        f"📱 <b>Результаты OSINT поиска</b>\n"
        f"{'─' * 30}\n\n"
        
        f"📞 <b>Номер:</b> {phone_info.get('international')}\n"
        f"📍 <b>Страна:</b> {phone_info.get('country', 'Неизвестно')}\n"
        f"📡 <b>Оператор:</b> {phone_info.get('operator', 'Неизвестно')}\n"
        f"🕐 <b>Время поиска:</b> {result['search_time'][:19]}\n\n"
        
        f"📊 <b>Статистика:</b>\n"
        f"• Всего проверено: {stats['total_services']}\n"
        f"• Найдено аккаунтов: {stats['found_services']}\n"
        f"• Успешность: {stats['success_rate']:.1f}%\n\n"
        
        f"{'─' * 30}\n"
    )
    
    # Telegram
    if 'telegram' in results and results['telegram'].get('exists'):
        tg = results['telegram']
        report += (
            f"📱 <b>Telegram</b> ✅\n"
            f"• Имя: {tg.get('first_name', 'Неизвестно')}\n"
            f"• Username: @{tg.get('username', 'Нет')}\n\n"
        )
    else:
        report += "📱 <b>Telegram</b> ❌ Не найден\n\n"
    
    # VK
    if 'vk' in results and results['vk'].get('exists'):
        vk = results['vk']
        report += (
            f"👤 <b>ВКонтакте</b> ✅\n"
            f"• Имя: {vk.get('first_name', '')} {vk.get('last_name', '')}\n"
            f"• Город: {vk.get('city', 'Неизвестно')}\n"
            f"• Онлайн: {'Да' if vk.get('online') else 'Нет'}\n"
            f"• Ссылка: {vk.get('profile_url', '')}\n\n"
        )
    else:
        report += "👤 <b>ВКонтакте</b> ❌ Не найден\n\n"
    
    # Другие соцсети
    if 'social' in results:
        social = results['social']
        if social.get('found'):
            report += "🌐 <b>Другие соцсети</b> ✅\n"
            for platform, data in social.get('results', {}).items():
                if data.get('exists'):
                    report += f"• {platform.capitalize()}: Найден\n"
        else:
            report += "🌐 <b>Другие соцсети</b> ❌ Не найдены\n"
    
    report += f"\n{'─' * 30}\n"
    report += "💡 <i>Для нового поиска используйте /osint</i>"
    
    return report


@router.callback_query(F.data == "search_again")
async def callback_search_again(callback: CallbackQuery, state: FSMContext):
    """Повторный поиск"""
    await callback.answer()
    await callback.message.delete()
    await cmd_osint(callback.message, state)


@router.callback_query(F.data == "export_report")
async def callback_export(callback: CallbackQuery):
    """Экспорт отчета"""
    await callback.answer("Функция экспорта в разработке")