from aiogram import BaseMiddleware
from typing import Callable, Awaitable, Dict, Any

class ServicesMiddleware(BaseMiddleware):
    def __init__(self, agent_service):
        self.agent_service = agent_service

    async def __call__(self, handler: Callable, event: Any, data: Dict[str, Any]) -> Any:
        data["ai"] = self.agent_service
        return await handler(event, data)


# class ServicesMiddleware(BaseMiddleware):
#     def __init__(self, db_service, tracker_cache_service):
#         self.db_service = db_service
#         self.tracker_cache_service = tracker_cache_service
# async def on_pre_process_message(self, data: dict):
#     data["db_service"] = self.db_service
#     data["tracker_cache_service"] = self.tracker_cache_service