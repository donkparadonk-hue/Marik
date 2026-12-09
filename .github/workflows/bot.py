import asyncio
import logging
import os
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# --- НАСТРОЙКИ ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "9284145634:AAGNLsheMhLxPstrZ5Fhl_1SsAKmrLzZ-WY") 
ADMIN_ID = 7496320229  # Твой Telegram ID

# Ссылки
PROJECT_LINK = "https://t.me/MoscowRussia_Online"
DISCORD_LINK = "https://discord.gg/B6HwnMU3e"
FORUM_LINK = "https://forum-moscow-russia.samp.date/index.php" # <--- ДОБАВИЛ СЮДА
SUPPORT_DISCORD = "https://discord.com/users/1580267330666234029"
SUPPORT_TG = "tg://user?id=7496320229"

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- ВЕБ-СЕРВЕР ДЛЯ RENDER ---
class WebServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), WebServer)
    server.serve_forever()

# --- КЛАВИАТУРЫ ---

def get_main_menu():
    kb = [
        [KeyboardButton(text="🛠 Техподдержка"), KeyboardButton(text="📩 Мои обращения")],
        [KeyboardButton(text="📜 Правила"), KeyboardButton(text="🌐 Соц сети")],
        [KeyboardButton(text="📋 Форум"), KeyboardButton(text="💎 Донат")], # <--- ДОБАВИЛ КНОПКУ ФОРУМА
        [KeyboardButton(text="ℹ️ О боте"), KeyboardButton(text="🤝 Партнёрская программа")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def get_social_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🌐 Основной канал проекта", url=PROJECT_LINK))
    builder.row(InlineKeyboardButton(text="🎮 Официальный Дискорд", url=DISCORD_LINK))
    builder.row(InlineKeyboardButton(text="📋 Официальный Форум", url=FORUM_LINK)) # <--- ДОБАВИЛ СЮДА
    return builder.as_markup()

def get_donate_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="⭐ 1 звезда (100 BC)", callback_data="donate_1"))
    builder.row(InlineKeyboardButton(text="⭐ 5 звезд (500 BC)", callback_data="donate_5"))
    builder.row(InlineKeyboardButton(text="⭐ 10 звезд (1000 BC)", callback_data="donate_10"))
    return builder.as_markup()

def get_support_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✈️ Написать в Telegram", url=SUPPORT_TG))
    builder.row(InlineKeyboardButton(text="🎮 Написать в Discord", url=SUPPORT_DISCORD))
    return builder.as_markup()

# --- ОБРАБОТЧИКИ ---

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        "<b>Привет! Это основной бот Moscow Russia.</b>\n\n"
        "Здесь можно обратиться в техподдержку, почитать правила, "
        "найти наши соцсети и узнать про партнёрскую программу. "
        "Выбирайте пункт в меню внизу."
    )
    await message.answer(welcome_text, reply_markup=get_main_menu(), parse_mode="HTML")

@dp.message(F.text == "🌐 Соц сети")
async def cmd_social(message: types.Message):
    await message.answer("Выберите нужную ссылку:", reply_markup=get_social_kb())

@dp.message(F.text == "📋 Форум") # <--- ДОБАВИЛ ОБРАБОТЧИК ДЛЯ КНОПКИ ВНИЗУ
async def cmd_forum(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Перейти на Форум", url=FORUM_LINK))
    await message.answer("Нажмите на кнопку ниже, чтобы перейти на официальный форум проекта:", reply_markup=builder.as_markup())

@dp.message(F.text == "🛠 Техподдержка")
async def cmd_support(message: types.Message):
    await message.answer(
        "<b>Служба поддержки</b>\n\n"
        "Выберите, куда вам удобнее написать:",
        reply_markup=get_support_kb(),
        parse_mode="HTML"
    )

@dp.message(F.text == "📩 Мои обращения")
async def cmd_my_tickets(message: types.Message):
    await message.answer("У вас пока нет активных обращений в техподдержку. Если проблема возникла, нажмите «🛠 Техподдержка».")

@dp.message(F.text == "📜 Правила")
async def cmd_rules(message: types.Message):
    rules_text = (
        "<b>📜 Правила проекта Moscow Russia:</b>\n\n"
        "1. Уважайте других участников.\n"
        "2. Запрещен спам и реклама без согласования.\n"
        "3. Не нарушайте законодательство РФ.\n"
        "4. За нарушение правил — бан без предупреждения."
    )
    await message.answer(rules_text, parse_mode="HTML")

@dp.message(F.text == "ℹ️ О боте")
async def cmd_about(message: types.Message):
    await message.answer("Этот бот создан для удобной связи с проектом <b>Moscow Russia</b>. Сделан на Python (aiogram 3).", parse_mode="HTML")

@dp.message(F.text == "💎 Донат")
async def cmd_donate(message: types.Message):
    text = (
        "<b>💎 Поддержка проекта</b>\n\n"
        "Вы можете поддержать нас звездами Telegram ⭐.\n"
        "Курс: <b>100 BC = 1 звезда</b>.\n\n"
        "Выберите количество звезд для поддержки:"
    )
    await message.answer(text, reply_markup=get_donate_kb(), parse_mode="HTML")

@dp.message(F.text == "🤝 Партнёрская программа")
async def cmd_partner(message: types.Message):
    await message.answer("🤝 По вопросам партнерства и рекламы пишите: @mariiknarik")

@dp.callback_query(F.data.startswith("donate_"))
async def process_donate(callback: types.CallbackQuery):
    stars = callback.data.split("_")[1]
    await callback.answer(f"Вы выбрали донат на {stars} звезд. Спасибо!", show_alert=True)
    await callback.message.answer(f"Вы выбрали донат на {stars} звезд. Для оплаты перейдите по ссылке: {PROJECT_LINK}")

# --- ЗАПУСК ---
async def main():
    Thread(target=run_web_server, daemon=True).start()
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
