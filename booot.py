import logging
import os
from aiogram import Bot, Dispatcher, executor, types

API_TOKEN = os.getenv("API_TOKEN")   # токен берём из Render → Environment Variables
ADMIN_ID = int(os.getenv("ADMIN_ID"))  # твой Telegram ID, тоже из Render

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# Когда пишет обычный пользователь
@dp.message_handler(lambda msg: msg.from_user.id != ADMIN_ID)
async def forward_to_admin(message: types.Message):
    await bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)
    await bot.send_message(
        ADMIN_ID,
        f"👆 Сообщение от {message.from_user.first_name} (id={message.from_user.id})"
    )

# Когда ты отвечаешь на пересланное сообщение
@dp.message_handler(lambda msg: msg.from_user.id == ADMIN_ID, content_types=types.ContentTypes.ANY)
async def reply_to_user(message: types.Message):
    if not message.reply_to_message or not message.reply_to_message.forward_from:
        await message.answer("⚠️ Ответь на пересланное сообщение, чтобы бот понял, кому отправить.")
        return

    user_id = message.reply_to_message.forward_from.id

    if message.text:
        await bot.send_message(user_id, message.text)
    if message.photo:
        await bot.send_photo(user_id, message.photo[-1].file_id, caption=message.caption)

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
