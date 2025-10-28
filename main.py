import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import (Message, CallbackQuery, InlineKeyboardMarkup,
                           InlineKeyboardButton, InputMediaPhoto, InputMediaVideo)
from aiogram.filters import Command
from aiogram.client.default import DefaultBotProperties

# === НАСТРОЙКИ ===
BOT_TOKEN = "8338569523:AAF_VO5v1qfG1j6kLLh0KrU8Hten2IR8CgQ"
CHANNEL = "@proverka_film"  # ИЛИ числовой -100xxxxxxxxxx для приватного
OWNER_ID = 283314331             # ваш User ID (число)
INFO_TEXT = 'Название: сериал «ОА» (2016)'

ALLOWED_STATUSES = {"member", "administrator", "creator"}
BUTTON_TEXT = "🎬 Узнать название"

dp = Dispatcher()

def post_keyboard() -> InlineKeyboardMarkup:
    # Кнопка берёт текст из переменной BUTTON_TEXT
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BUTTON_TEXT, callback_data="get_info")]
        ]
    )

async def is_subscriber(bot: Bot, user_id: int, chat_id: int | str) -> bool:
    try:
        m = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
        return getattr(m, "status", None) in ALLOWED_STATUSES
    except Exception:
        return False

# === КОМАНДЫ ДЛЯ АДМИНА (ТЕБЯ) ===
@dp.message(Command("start"))
async def on_start(message: Message):
    await message.answer(
        "Бот готов.\n"
        "Команда для публикации в канал: /publish\n"
        "Затем пришли видео/фото/текст — я выложу пост в канал с кнопкой."
    )
# === Команда для смены текста всплывашки ===
INFO_TEXT = 'Название «Красота небесная» (2021)'  # ← оставляем как начальное значение

@dp.message(Command("setinfo"))
async def set_info(message: Message):
    global INFO_TEXT
    if message.from_user.id != OWNER_ID:
        return await message.answer("Эта команда только для владельца.")
    # Отрезаем команду и берём остальной текст
    new_text = message.text.replace("/setinfo", "").strip()
    if not new_text:
        return await message.answer("Используй формат:\n/setinfo Твоё новое название")
    INFO_TEXT = new_text
    await message.answer(f"✅ Новое название сохранено:\n\n{INFO_TEXT}")

@dp.message(Command("publish"))
async def publish_hint(message: Message):
    if message.from_user.id != OWNER_ID:
        return await message.answer("Команда только для владельца.")
    await message.answer(
        "Ок! Пришли одним следующим сообщением:\n"
        "• Видео (или фото),\n"
        "• ИЛИ просто текст,\n"
        "я опубликую это в канале с кнопкой «🎬 Узнать название»."
    )
@dp.message(Command("setbutton"))
async def set_button_text(message: Message):
    global BUTTON_TEXT
    if message.from_user.id != OWNER_ID:
        return await message.answer("Эта команда только для владельца.")
    new_text = message.text.replace("/setbutton", "").strip()
    if not new_text:
        return await message.answer("Используй формат:\n/setbutton Новый текст кнопки")
    BUTTON_TEXT = new_text
    await message.answer(f"✅ Новый текст для кнопки сохранён:\n{BUTTON_TEXT}")

# Ловим СЛЕДУЮЩЕЕ сообщение владельца и публикуем в канал
@dp.message(F.from_user.id == OWNER_ID)
async def owner_content_router(message: Message, bot: Bot):
    # Этот обработчик будет срабатывать на любые твои сообщения после /publish
    # Публикуем в канал С ТЕЙ ЖЕ кнопкой
    kb = post_keyboard()

    if message.video:
        await bot.send_video(CHANNEL, message.video.file_id,
                             caption=message.caption or "",
                             reply_markup=kb)
        return await message.answer("✅ Выложила видео в канал с кнопкой.")
    if message.photo:
        # Берём самое большое фото
        file_id = message.photo[-1].file_id
        await bot.send_photo(CHANNEL, file_id,
                             caption=message.caption or "",
                             reply_markup=kb)
        return await message.answer("✅ Выложила фото в канал с кнопкой.")
    if message.text and not message.text.startswith("/"):
        await bot.send_message(CHANNEL, message.text, reply_markup=kb)
        return await message.answer("✅ Выложила текст в канал с кнопкой.")

    # Если это команда или неподдерживаемый тип — просто игнор
    # Можно добавить подсказку:
    # await message.answer("Пришли видео/фото/текст для публикации.")

# === ОБРАБОТЧИК КНОПКИ ПОД ПОСТОМ В КАНАЛЕ ===
@dp.callback_query(F.data == "get_info")
async def on_get_info(cb: CallbackQuery, bot: Bot):
    ok = await is_subscriber(bot, cb.from_user.id, CHANNEL)
    if ok:
        # Покажем всплывашку (alert) прямо поверх канала
        await cb.answer(INFO_TEXT, show_alert=True)
    else:
        await cb.answer("Подпишись на канал, затем нажми ещё раз.", show_alert=True)

async def main():
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
