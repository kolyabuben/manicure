import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiohttp import web

# --- КОНФИГУРАЦИЯ ---
# ВАЖНО: Токен должен быть в кавычках!
TOKEN = "8786312893:AAHO7HqXjY59DMkqPGJz0X2RjFdZRZLD8Ok"
ADMIN_ID = 8702995671 

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- КЛАВИАТУРА ---
def main_menu():
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text="💅 Прайс-лист"), types.KeyboardButton(text="📸 Мои работы"))
    builder.row(types.KeyboardButton(text="📅 Записаться"), types.KeyboardButton(text="📍 Где я нахожусь?"))
    return builder.as_markup(resize_keyboard=True)

# --- ОБРАБОТЧИКИ ---

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\nЯ помогу тебе записаться на маникюр. Выбери нужный пункт в меню ниже:",
        reply_markup=main_menu()
    )

@dp.message(F.text == "💅 Прайс-лист")
async def price(message: types.Message):
    text = (
        "💰 **Наши услуги:**\n\n"
        "• Маникюр (комби) — 400 грн\n"
        "• Покрытие гель-лаком — 500 грн\n"
        "• Наращивание — от 700 грн\n"
        "• Снятие чужой работы — 100 грн"
    )
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "📍 Где я нахожусь?")
async def location(message: types.Message):
    await message.answer("🏠 Адрес: ул. Красоты, 15 (центр города).\nВход со двора!")

@dp.message(F.text == "📸 Мои работы")
async def portfolio(message: types.Message):
    await message.answer("Посмотреть мои работы можно в Instagram: [ТВОЯ_ССЫЛКА]", parse_mode="Markdown")

@dp.message(F.text == "📅 Записаться")
async def book(message: types.Message):
    await message.answer("Напиши свой **номер телефона** и **желаемую дату**, и мастер свяжется с тобой! 👇")

@dp.message()
async def forward_to_admin(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await bot.send_message(
            ADMIN_ID, 
            f"🔔 **НОВАЯ ЗАПИСЬ!**\n\nОт: @{message.from_user.username}\nИмя: {message.from_user.full_name}\nТекст: {message.text}"
        )
        await message.answer("✅ Спасибо! Я передала информацию мастеру, скоро тебе ответят.")

# --- ХИТРОСТЬ ДЛЯ RENDER ---
async def handle_web(request):
    return web.Response(text="Bot is running!")

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Сначала запускаем веб-сервер
    app = web.Application()
    app.router.add_get("/", handle_web)
    runner = web.AppRunner(app)
    await runner.setup()
    
    # Порт берем из настроек Render или ставим 10000
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logging.info(f"Web server started on port {port}")

    # Теперь запускаем бота
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped")