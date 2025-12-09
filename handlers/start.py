from aiogram import Router, F, Bot
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from services.agents import AbstractAgent
from services import keep_tg_action_while

start_router = Router()

@start_router.message()
async def on_start_command(message: Message, ai: AbstractAgent, bot: Bot):
    ai_response = await keep_tg_action_while(
        message.chat.id,
        ai.generate_response,
        bot,'typing',
        message.text
    )

    await message.reply(ai_response)