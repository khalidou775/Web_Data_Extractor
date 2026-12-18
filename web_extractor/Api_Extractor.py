"""Extracteurs API REST """
from urllib.parse import urljoin, urlparse
import csv
import io
import json
import re
from bs4 import BeautifulSoup
from .base import BaseExtractor, ExtractionResult
from .errors import ExtractionError

class ApiExtractor(BaseExtractor):
    """Extraction API REST."""
    def extract(self) -> ExtractionResult:
        cfg = self.config
        headers = dict(cfg.headers)
        params = dict(cfg.params)

        response = self.get(cfg.url, params=params, headers=headers)
        try:
            payload = response.json()
        except ValueError:
            raise ExtractionError(f"Réponse JSON invalide: {cfg.name}") from None

        data = payload
        for part in cfg.options.get("data_path", "").split("."):
            if part:
                try:
                    data = data[int(part)] if isinstance(data, list) else data[part]
                except (KeyError, IndexError, ValueError, TypeError):
                    raise ExtractionError(f"data_path invalide: {cfg.name}") from None

        records = data if isinstance(data, list) else ([data] if data is not None else [])
        path = self.storage.save_records(cfg.output_dir, cfg.name, records, cfg.output_format)
        return ExtractionResult(cfg.name, cfg.type, str(path), len(records), {"pages": 1})