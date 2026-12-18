"""Extracteurs CSV"""
from urllib.parse import urljoin, urlparse
import csv
import io
import json
import re
from bs4 import BeautifulSoup
from .base import BaseExtractor, ExtractionResult
from .errors import ExtractionError

class CsvDownloader(BaseExtractor):
    """Résout un lien CSV direct ou via sélecteur HTML et télécharge le fichier."""

    def extract(self) -> ExtractionResult:
        cfg = self.config
        opts = cfg.options

        url = cfg.url
        if opts.get("download_selector"):
            html = self.get(url, headers=cfg.headers).text
            link = BeautifulSoup(html, "html.parser").select_one(opts["download_selector"])
            if link is None or not link.get("href"):
                raise ExtractionError(f"Lien de téléchargement introuvable: {cfg.name}")
            url = urljoin(url, link["href"])

        content = self.get(url, headers=cfg.headers).content
        if not content:
            raise ExtractionError(f"Fichier vide: {cfg.name}")

        if opts.get("validate_csv", True):
            try:
                text = content.decode(opts.get("encoding", "utf-8-sig"))
                sample = text[:4096]
                if "<html" in sample.lower() or "<!doctype html" in sample.lower():
                    raise ValueError("HTML au lieu de CSV")
                next(csv.reader(io.StringIO(text), delimiter=opts.get("delimiter", ",")))
            except (UnicodeError, ValueError, StopIteration):
                raise ExtractionError(f"Contenu CSV invalide: {cfg.name}") from None

        path = self.storage.save_bytes(cfg.output_dir, cfg.name, content, "csv")
        return ExtractionResult(cfg.name, cfg.type, str(path), len(content), {"unit": "bytes"})