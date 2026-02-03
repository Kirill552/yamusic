"""Обработчики сообщений Telegram-бота."""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, URLInputFile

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

Это тестовое задание от <a href="https://izhevsk.hh.ru/resume/71ece43bff0f2d9d220039ed1f696e4b614a37">Новикова Кирилла</a> для компании <b>UpSound</b> 🎧

🎤 Пришлите ссылку на трек из Яндекс.Музыки — я покажу обложку и всю информацию о треке!

✨ Поддерживаемые форматы:
• <code>https://music.yandex.ru/album/.../track/...</code>
• <code>https://music.yandex.ru/track/...</code>

🔗 Ссылки с UTM-метками тоже работают!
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
    caption = f"""
🎵 <b>{track_info.title}</b>

🎤 <b>Исполнитель:</b> {track_info.artists}
⏱ <b>Длительность:</b> {track_info.duration}
""".strip()

    if track_info.album:
        caption += f"\n💿 <b>Альбом:</b> {track_info.album}"

    if track_info.year:
        caption += f"\n📅 <b>Год:</b> {track_info.year}"

    if track_info.genre:
        caption += f"\n🎸 <b>Жанр:</b> {track_info.genre}"

    # Кнопка для открытия в Яндекс.Музыке
    track_url = f"https://music.yandex.ru/track/{track_info.track_id}"
    if track_info.album_id:
        track_url = f"https://music.yandex.ru/album/{track_info.album_id}/track/{track_info.track_id}"

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎧 Открыть в Яндекс.Музыке", url=track_url)]
        ]
    )

    # Отправляем обложку с информацией
    if track_info.cover_url:
        try:
            photo = URLInputFile(track_info.cover_url)
            await message.answer_photo(
                photo=photo,
                caption=caption,
                parse_mode="HTML",
                reply_markup=keyboard,
            )
        except Exception:
            # Если не удалось отправить фото, отправляем текст
            await message.answer(caption, parse_mode="HTML", reply_markup=keyboard)
    else:
        await message.answer(caption, parse_mode="HTML", reply_markup=keyboard)
