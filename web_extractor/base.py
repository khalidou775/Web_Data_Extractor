"""Contrat commun des extracteurs."""
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any
import httpx
from .config import SourceConfig
from .errors import ExtractionError
from .storage import LocalStorage

@dataclass
class ExtractionResult:
    source: str
    kind: str
    path: str
    count: int
    metadata: dict[str, Any]

class BaseExtractor(ABC):
    """Interface extensible pour les sources d'extraction."""
    def __init__(self, config: SourceConfig, storage: LocalStorage | None = None):
        self.config = config
        self.storage = storage or LocalStorage()

    @abstractmethod
    def extract(self) -> ExtractionResult:
        """Extrait, persiste et retourne les métadonnées."""

    def get(self, url: str, *, params: dict | None = None, headers: dict | None = None) -> httpx.Response:
        """GET avec retries pour erreurs transitoires et backoff exponentiel."""
        cfg = self.config
        for attempt in range(cfg.retries):
            try:
                with httpx.Client(timeout=cfg.timeout, follow_redirects=True) as client:
                    response = client.get(url, params=params, headers=headers)
                if response.status_code in (429, 500, 502, 503, 504):
                    response.raise_for_status()
                response.raise_for_status()
                return response
            except (httpx.TimeoutException, httpx.TransportError, httpx.HTTPStatusError) as exc:
                retryable = not isinstance(exc, httpx.HTTPStatusError) or exc.response.status_code in (429,500,502,503,504)
                if attempt == cfg.retries - 1 or not retryable:
                    raise ExtractionError(f"Échec HTTP pour {cfg.name} ({type(exc).__name__})") from None
                time.sleep(min(2 ** attempt, 16))
        raise ExtractionError(f"Échec HTTP pour {cfg.name}")
