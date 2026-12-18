"""Extracteurs HTML Data."""
from urllib.parse import urljoin, urlparse
import csv
import io
import json
import re
import copy
from bs4 import BeautifulSoup
from .base import BaseExtractor, ExtractionResult
from .errors import ExtractionError

class WebScraper(BaseExtractor):
    """Extrait des champs à partir de conteneurs HTML."""
    def extract(self) -> ExtractionResult:
        cfg = self.config
        opts = cfg.options
        html = self.get(cfg.url, headers=cfg.headers).text
        soup = BeautifulSoup(html, "html.parser")
        containers = soup.select(opts.get("item_selector", "body"))
        if opts.get("group_siblings"):
            starts = {id(c) for c in containers}
            containers = [self._group(c, starts) for c in containers]
        row_selector = opts.get("row_selector")
        skip_rows = opts.get("skip_rows", 0)
        rows = []
        for container in containers:
            if row_selector:
                # une ligne de sortie par élément row_selector ; les champs "scope: group" restent lus dans le groupe
                scopes = container.select(row_selector)[skip_rows:]
            else:
                scopes = [container]
            for scope in scopes:
                row = {}
                for name, spec in opts["fields"].items():
                    if isinstance(spec, str):
                        spec = {"selector": spec}
                    base = container if spec.get("scope") == "group" else scope
                    node = base.select_one(spec["selector"])
                    row[name] = (node.get(spec["attribute"]) if spec.get("attribute") else node.get_text(" ", strip=True)) if node else None
                rows.append(row)
        if not rows and opts.get("require_rows", True): raise ExtractionError(f"Aucune donnée trouvée: {cfg.name}")
        print("self.storage.save_records")
        path = self.storage.save_records(cfg.output_dir, cfg.name, rows, cfg.output_format)
        return ExtractionResult(cfg.name, cfg.type, str(path), len(rows), {"selector": opts.get("item_selector", "body")})

    @staticmethod
    def _group(start, starts):
        """Copie `start` et ses frères suivants dans un <div>, jusqu'au prochain début de groupe."""
        wrapper = BeautifulSoup("<div></div>", "html.parser").div
        wrapper.append(copy.copy(start))
        for sib in start.next_siblings:
            if getattr(sib, "name", None) is None:   # texte, commentaire
                continue
            if id(sib) in starts:
                break
            wrapper.append(copy.copy(sib))
        return wrapper