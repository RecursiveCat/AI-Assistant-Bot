from aiogram import Bot

import asyncio
import inspect

async def keep_tg_action_while(chat_id, func, bot: Bot, action_type='typing', *args, **kwargs):
    print(func)
    is_func_executed = False
    output = None

    async def keep_typing():
        while not is_func_executed:
            await bot.send_chat_action(chat_id, action_type)
            await asyncio.sleep(5)

    async def executor():
        nonlocal is_func_executed, output

        if inspect.iscoroutinefunction(func):
            output = await func(*args, **kwargs)
        else:
            output = await asyncio.to_thread(func, *args, **kwargs)

        is_func_executed = True

    await asyncio.gather(
        keep_typing(),
        executor(),
    )

    return output