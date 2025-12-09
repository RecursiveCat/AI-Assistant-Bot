from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from handlers import all_routers
from services.agents import AbstractAgent, ChatGPTAgent
from services import OpenAIChromaDocsManager
from middlewares import ServicesMiddleware

import config

from loguru import logger

async def start_bot():
    bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    for router in all_routers:
        dp.include_router(router)

    docs_manager = OpenAIChromaDocsManager(AI_EMBEDDINGS_MODEL=config.AI_EMBEDDINGS_MODEL,
                                           OPENAI_TOKEN=config.OPENAI_TOKEN)
    docs_manager.load_docs(allowed_doc_formats=('txt','pdf','docx'))

    dp.update.outer_middleware(ServicesMiddleware(
            agent_service = ChatGPTAgent(AI_MODEL=config.AI_MODEL, OPENAI_TOKEN=config.OPENAI_TOKEN,
                                         retrieve_docs_fn=lambda q, k=3: docs_manager.vectorstore.similarity_search(q, k=k),
    )))

    await dp.start_polling(bot)


if __name__ == '__main__':
    logger.info('Бот запущен')

    import asyncio
    asyncio.run(start_bot())

