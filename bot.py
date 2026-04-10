import asyncio
import html
import logging
import traceback

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from config import settings
from llm import ask_llm


logging.basicConfig(level=logging.INFO)

router = Router()

SYSTEM_PROMPT = (
    "Ты полезный и вежливый Telegram-бот. "
    "Отвечай кратко, понятно и по делу. "
    "Если пользователь просит код, пиши рабочий код."
)

chat_histories: dict[int, list[dict[str, str]]] = {}

MAX_HISTORY_MESSAGES = 12


def get_history(chat_id: int) -> list[dict[str, str]]:
    if chat_id not in chat_histories:
        chat_histories[chat_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return chat_histories[chat_id]


def trim_history(history: list[dict[str, str]]) -> None:
    # Оставляем system + последние сообщения
    if len(history) > MAX_HISTORY_MESSAGES + 1:
        system_message = history[:1]
        recent_messages = history[-MAX_HISTORY_MESSAGES:]
        history[:] = system_message + recent_messages


async def send_formatted_answer(message: Message, answer: str) -> None:
    text = f"<b>Ответ:</b>\n{html.escape(answer)}"
    await message.answer(text)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Я Telegram-бот с подключением к LLM.\n"
        "Отправь мне любое сообщение, и я передам его в модель.\n\n"
        "Команда /help покажет краткую справку."
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Команды:\n"
        "/start — запуск бота\n"
        "/help — справка\n\n"
        "Напиши обычный текст, и я отправлю его в LLM.\n"
        "История диалога хранится в памяти контейнера."
    )


@router.message(F.text)
async def handle_text(message: Message) -> None:
    user_text = (message.text or "").strip()
    if not user_text:
        await message.answer("Пустое сообщение не обрабатываю.")
        return

    chat_id = message.chat.id
    history = get_history(chat_id)

    history.append({"role": "user", "content": user_text})
    trim_history(history)

    try:
        answer = await ask_llm(history)
    except Exception as e:
        logging.exception("LLM request failed")
        print("OPENROUTER ERROR:", repr(e))
        print(traceback.format_exc())
        history.pop()
        await message.answer(
            "Не удалось получить ответ от модели.\n"
            "Смотри ошибку в консоли."
        )
        return

    history.append({"role": "assistant", "content": answer})
    trim_history(history)

    await send_formatted_answer(message, answer)


async def main() -> None:
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())