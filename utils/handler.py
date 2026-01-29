import asyncio
import os
import uuid
from utils.util import *
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import F
from Dispatcher.disp import dp, DOWNLOAD_DIR

user_links = {}  # user_id -> url

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Надішли посилання на відео\n"
        "Після цього обереш якість"
    )


@dp.message(F.text.startswith("http"))
async def get_link(message: Message):
    user_links[message.from_user.id] = message.text.strip()

    if is_youtube(message.text.strip()):
        kb = InlineKeyboardBuilder()
        kb.button(text="🎥 Best", callback_data="q_best")
        kb.button(text="📺 720p", callback_data="q_720")
        kb.button(text="📼 480p", callback_data="q_480")
        kb.adjust(2)

        await message.answer("🎚 Обери якість:", reply_markup=kb.as_markup())
    else:
        await process_quality_auto(message.from_user.id, message)


async def process_quality_auto(user_id, message_obj):
    url = user_links.get(user_id)
    if not url:
        await message_obj.answer("❌ Посилання не знайдено")
        return

    user_folder = os.path.join(DOWNLOAD_DIR, str(uuid.uuid4()))
    os.makedirs(user_folder, exist_ok=True)
    status = await message_obj.answer("⏳ Скачую...")

    try:
        await asyncio.to_thread(download_video, url, "best", user_folder)
        clean_folder(user_folder)

        files = [f for f in os.listdir(user_folder) if f.lower().endswith(".mp4")]
        if not files:
            raise Exception("Не знайдено відео після скачування")

        video_path = os.path.join(user_folder, files[0])

        # перевірка розміру
        if os.path.getsize(video_path) > 50*1024*1024:
            await message_obj.answer("❌ Відео більше 50MB, не можна відправити через Telegram")
        else:
            video_file = FSInputFile(video_path)
            await message_obj.answer_video(video_file)

    except Exception as e:
        await message_obj.answer(f"❌ Помилка при завантаженні:\n{e}")

    finally:
        await status.delete()
        clean_folder(user_folder)


@dp.callback_query(F.data.startswith("q_"))
async def process_quality(call: CallbackQuery):
    await call.answer()

    quality = call.data.replace("q_", "")
    url = user_links.get(call.from_user.id)

    if not url:
        await call.message.answer("❌ Посилання не знайдено")
        return

    user_folder = os.path.join(DOWNLOAD_DIR, str(uuid.uuid4()))
    os.makedirs(user_folder, exist_ok=True)

    status = await call.message.answer("⏳ Скачую відео...")

    try:
        await asyncio.to_thread(download_video, url, quality, user_folder)

        files = os.listdir(user_folder)
        if not files:
            raise Exception("No file")

        video_path = os.path.join(user_folder, files[0])
        if os.path.getsize(video_path) > 50*1024*1024:  # 50 MB
            await call.message.answer("❌ Відео більше 50MB, не можна відправити через Telegram")
        else:
            video_file = FSInputFile(video_path)
            await call.message.answer_video(video_file)


    except Exception as e:
        await call.message.answer(f"❌ Помилка при завантаженні: {e}")

    finally:
        clean_folder(user_folder)
        await status.delete()
