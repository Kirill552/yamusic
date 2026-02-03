"""Модуль для работы с API Яндекс.Музыки."""

import re
from dataclasses import dataclass

from yandex_music import Client


@dataclass
class TrackInfo:
    """Информация о треке."""

    title: str
    artists: str
    duration: str
    album: str | None = None
    cover_url: str | None = None


class YandexMusicClient:
    """Клиент для получения информации о треках."""

    # Паттерн для извлечения track_id из URL
    # Поддерживает форматы:
    # - https://music.yandex.ru/album/123/track/456
    # - https://music.yandex.ru/track/456
    TRACK_URL_PATTERN = re.compile(
        r"music\.yandex\.(?:ru|com|kz|by)/(?:album/\d+/)?track/(\d+)"
    )

    def __init__(self, token: str):
        self.client = Client(token).init()

    def extract_track_id(self, url: str) -> str | None:
        """Извлекает ID трека из URL Яндекс.Музыки."""
        match = self.TRACK_URL_PATTERN.search(url)
        return match.group(1) if match else None

    def get_track_info(self, track_id: str) -> TrackInfo | None:
        """Получает информацию о треке по ID."""
        try:
            tracks = self.client.tracks([track_id])
            if not tracks:
                return None

            track = tracks[0]

            # Форматируем длительность из миллисекунд в мин:сек
            duration_ms = track.duration_ms or 0
            minutes = duration_ms // 60000
            seconds = (duration_ms % 60000) // 1000
            duration = f"{minutes}:{seconds:02d}"

            # Собираем имена артистов
            artists = ", ".join(
                artist.name for artist in (track.artists or [])
            )

            # Название альбома
            album = None
            if track.albums:
                album = track.albums[0].title

            # URL обложки
            cover_url = None
            if track.cover_uri:
                cover_url = f"https://{track.cover_uri.replace('%%', '400x400')}"

            return TrackInfo(
                title=track.title or "Без названия",
                artists=artists or "Неизвестный исполнитель",
                duration=duration,
                album=album,
                cover_url=cover_url,
            )
        except Exception:
            return None
