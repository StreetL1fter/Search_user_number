import asyncio
import logging
import sys
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Проверяем установку aiogram
try:
    from aiogram import Bot, Dispatcher, types
    from aiogram.filters import Command
    from aiogram.types import Message, CallbackQuery
    from aiogram.enums import ParseMode
    from aiogram.client.default import DefaultBotProperties
except ImportError as e:
    logger.error(f"❌ Ошибка импорта aiogram: {e}")
    logger.info("Установите aiogram: pip install aiogram")
    sys.exit(1)


# Обработчик команды /start
async def cmd_start(message: Message):
    user = message.from_user
    logger.info(f"User {user.id} started the bot")
    
    await message.answer(
        f"👋 <b>Привет, {user.first_name}!</b>\n\n"
        "Я бот для поиска информации по номеру телефона.\n"
        "Вот что я умею:\n\n"
        "📌 <b>Команды:</b>\n"
        "/start - Начать работу\n"
        "/help - Показать справку\n"
        "/info - Информация о боте\n\n"
        "📱 Просто отправь мне номер телефона, и я попробую найти информацию!",
        parse_mode=ParseMode.HTML
    )


# Обработчик команды /help
async def cmd_help(message: Message):
    help_text = (
        "📋 <b>Доступные команды:</b>\n\n"
        "/start - Начать работу с ботом\n"
        "/help - Показать эту справку\n"
        "/info - Информация о боте\n\n"
        "📱 <b>Поиск по номеру телефона:</b>\n"
        "Просто отправьте номер в одном из форматов:\n"
        "<code>+79991234567</code>\n"
        "<code>89991234567</code>\n"
        "<code>9991234567</code>\n\n"
        "⚠️ <i>Бот ищет информацию только в открытых источниках.</i>"
    )
    await message.answer(help_text, parse_mode=ParseMode.HTML)


# Обработчик команды /info
async def cmd_info(message: Message):
    info_text = (
        "🤖 <b>Информация о боте</b>\n\n"
        "📦 <b>Технологии:</b>\n"
        "• Python 3.11+\n"
        "• Aiogram 3.x\n"
        "• Асинхронность\n\n"
        "🔍 <b>Возможности:</b>\n"
        "• Поиск по номеру телефона\n"
        "• Определение оператора\n"
        "• Поиск в соцсетях (в разработке)\n\n"
        "👨‍💻 <b>Версия:</b> 1.0.0"
    )
    await message.answer(info_text, parse_mode=ParseMode.HTML)


# Обработчик текстовых сообщений (номер телефона)
async def handle_phone_number(message: Message):
    phone = message.text.strip()
    
    # Простая проверка на номер телефона
    import re
    phone_pattern = r'^(\+?7|8)?[\s\-]?\(?[0-9]{3}\)?[\s\-]?[0-9]{3}[\s\-]?[0-9]{2}[\s\-]?[0-9]{2}$'
    
    if re.match(phone_pattern, phone):
        # Очищаем номер от лишних символов
        clean_phone = ''.join(filter(str.isdigit, phone))
        if len(clean_phone) == 11 and (clean_phone.startswith('7') or clean_phone.startswith('8')):
            await message.answer(
                f"🔍 <b>Поиск по номеру:</b> <code>{phone}</code>\n\n"
                "⏳ Идет поиск информации...\n"
                "Пожалуйста, подождите.",
                parse_mode=ParseMode.HTML
            )
            
            # Здесь будет логика поиска
            # Пока просто имитируем
            await asyncio.sleep(2)
            
            await message.answer(
                f"📊 <b>Результаты поиска для {phone}:</b>\n\n"
                "📱 <b>Информация о номере:</b>\n"
                f"• Страна: Россия\n"
                f"• Оператор: Определяется...\n\n"
                "👤 <b>Найдено в соцсетях:</b>\n"
                "• Telegram: ❌ Не найден\n"
                "• ВКонтакте: ❌ Не найден\n"
                "• Instagram: ❌ Не найден\n\n"
                "💡 <i>Функция поиска в разработке.</i>",
                parse_mode=ParseMode.HTML
            )
        else:
            await message.answer(
                "❌ <b>Неверный формат номера</b>\n\n"
                "Пожалуйста, введите номер в формате:\n"
                "<code>+79991234567</code> или <code>89991234567</code>",
                parse_mode=ParseMode.HTML
            )
    else:
        # Если не номер - просто эхо
        await message.answer(
            f"📨 Вы написали: {phone}\n\n"
            "Используйте /help для списка команд.",
            parse_mode=ParseMode.HTML
        )


async def main():
    # Получаем токен
    token = os.getenv('BOT_TOKEN')
    if not token:
        logger.error("❌ BOT_TOKEN не найден в .env файле!")
        logger.info("Создайте файл .env с содержимым: BOT_TOKEN=ваш_токен")
        return
    
    logger.info(f"✅ Токен найден: {token[:10]}...")
    
    # Создаем бота
    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Создаем диспетчер
    dp = Dispatcher()
    
    # Регистрируем обработчики
    dp.message.register(cmd_start, Command("start"))
    dp.message.register(cmd_help, Command("help"))
    dp.message.register(cmd_info, Command("info"))
    dp.message.register(handle_phone_number)
    
    logger.info("🚀 Бот запускается...")
    
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logger.info("👋 Бот остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка: {e}")