from aiogram import BaseMiddleware
from aiogram.types import Message
from typing import Callable, Awaitable, Dict, Any


class ResetFSM(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable,
        event: Message,
        data: Dict[str, Any]
    ):
        state = data.get("state")

        if state:
            current = await state.get_state()

            # Если нет активного состояния — не надо очищать 
            if current is None:
                return await handler(event, data)

            # Если пользователь отправил новую команду — сбросить FSM
            if event.text and event.text.startswith("/"):
                await state.clear()

        return await handler(event, data)
