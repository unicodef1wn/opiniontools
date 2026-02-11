import asyncio
import logging

from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from market_tracker import start_market_tracker
from order_tracker import start_order_tracker
from database import init_db   # ✅ импорт здесь

# routers
from routers.start import router as start_router
from routers.language import router as language_router
from routers.wallets import router as wallets_router
from routers.my_wallets import router as my_wallets_router
from routers.settings import router as settings_router
from routers.stats import router as stats_router
from routers.hot_markets import router as hot_markets_router
from routers.bot_stats import router as bot_stats_router

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

dp.include_router(start_router)
dp.include_router(language_router)
dp.include_router(wallets_router)
dp.include_router(my_wallets_router)
dp.include_router(settings_router)
dp.include_router(stats_router)
dp.include_router(hot_markets_router)
dp.include_router(bot_stats_router)


async def main():
    init_db()  # ✅ БЕЗ ЛИШНИХ ОТСТУПОВ, ПЕРВАЯ СТРОКА

    log.info(">>> BOT STARTING")

    asyncio.create_task(start_market_tracker(bot))
    asyncio.create_task(start_order_tracker(bot))

    log.info("🚀 Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
