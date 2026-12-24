import logging
import random
import time
from typing import Optional, Tuple
import requests
from requests.exceptions import RequestException

logger = logging.getLogger(__name__)


class HttpFetcher:
    """Модуль сетевых запросов с защитой от блокировок и повторными попытками."""

    def __init__(
        self,
        timeout: int = 10,
        max_retries: int = 3,
        delay_range: Tuple[float, float] = (2.0, 5.0),
        use_delay: bool = True,
    ):
        self.timeout = timeout
        self.max_retries = max_retries
        self.delay_range = delay_range
        self.use_delay = use_delay

        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
                "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
        )

    def fetch(self, url: str) -> Optional[str]:
        """
        Загружает HTML-код страницы по URL.
        При ошибках сети или кодах 403/404/429/500 не роняет программу, а возвращает None.
        """
        if self.use_delay:
            pause = random.uniform(*self.delay_range)
            logger.debug(f"Пауза {pause:.2f} сек. перед запросом к {url}")
            time.sleep(pause)

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.session.get(url, timeout=self.timeout)
                status = response.status_code

                if status == 200:
                    # Явно декодируем с учетом кодировки страницы (важно для символа £ и кириллицы)
                    response.encoding = response.apparent_encoding or "utf-8"
                    return response.text

                if status in (403, 404):
                    logger.warning(
                        f"Сайт вернул код {status} для {url}. Повторные попытки не требуются."
                    )
                    return None

                if status in (429, 500, 502, 503, 504):
                    logger.warning(
                        f"Ошибка сервера {status} для {url} (попытка {attempt}/{self.max_retries})."
                    )
                else:
                    logger.error(f"Неожиданный HTTP-статус {status} для {url}.")
                    return None

            except RequestException as exc:
                logger.warning(
                    f"Сетевой сбой при запросе {url} (попытка {attempt}/{self.max_retries}): {exc}"
                )

            # Если попытки еще остались — ждем немного дольше перед следующей
            if attempt < self.max_retries:
                backoff = attempt * 2
                time.sleep(backoff)

        logger.error(f"Не удалось загрузить страницу {url} после {self.max_retries} попыток.")
        return None
