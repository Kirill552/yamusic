"""Обработчики сообщений Telegram-бота."""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from .yandex import YandexMusicClient

router = Router()

# Клиент будет инициализирован в main.py
yandex_client: YandexMusicClient | None = None


def set_yandex_client(client: YandexMusicClient) -> None:
    """Устанавливает клиент Яндекс.Музыки для обработчиков."""
    global yandex_client
    yandex_client = client


WELCOME_MESSAGE = """
🎵 <b>Добрый день!</b>

Это тестовое задание от <b>Новикова Кирилла</b> для компании <b>UpSound</b> 🎧

🎤 Пришлите ссылку на трек из Яндекс.Музыки — я отправлю вам информацию об исполнителе и треке!

✨ Поддерживаемые форматы ссылок:
• <code>https://music.yandex.ru/album/.../track/...</code>
• <code>https://music.yandex.ru/track/...</code>
""".strip()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Обработчик команды /start."""
    await message.answer(WELCOME_MESSAGE, parse_mode="HTML")


@router.message(F.text)
async def handle_track_link(message: Message) -> None:
    """Обработчик ссылок на треки."""
    if not yandex_client:
        await message.answer("⚠️ Сервис временно недоступен")
        return

    text = message.text or ""

    # Пробуем извлечь ID трека из сообщения
    track_id = yandex_client.extract_track_id(text)

    if not track_id:
        await message.answer(
            "🤔 Не удалось распознать ссылку на трек.\n\n"
            "Пожалуйста, отправьте корректную ссылку на трек из Яндекс.Музыки."
        )
        return

    # Получаем информацию о треке
    track_info = yandex_client.get_track_info(track_id)

    if not track_info:
        await message.answer(
            "😔 Не удалось получить информацию о треке.\n"
            "Проверьте, что ссылка корректна и трек доступен."
        )
        return

    # Формируем красивый ответ
    response = f"""
🎵 <b>{track_info.title}</b>

🎤 <b>Исполнитель:</b> {track_info.artists}
⏱ <b>Длительность:</b> {track_info.duration}
""".strip()

    if track_info.album:
        response += f"\n💿 <b>Альбом:</b> {track_info.album}"

    await message.answer(response, parse_mode="HTML")
