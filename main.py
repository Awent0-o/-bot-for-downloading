# ---------- IMPORTS ----------#
from Dispatcher.disp import dp, bot
from utils.handler import *
import asyncio

# ---------- RUN BOT ----------#
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())