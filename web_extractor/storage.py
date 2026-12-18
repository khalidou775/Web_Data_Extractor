"""Stockage local, remplaçable par un adaptateur cloud."""
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4
import pandas as pd

class LocalStorage:
    """Persiste les données dans source/YYYY-MM-DD avec écriture atomique."""
    def directory(self, root: str, source: str) -> Path:
        folder = Path(root) / source / datetime.now(timezone.utc).strftime("%Y-%m-%d")
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def save_bytes(self, root: str, source: str, content: bytes, suffix: str = "csv") -> Path:
        folder = self.directory(root, source)
        target = folder / f"{datetime.now(timezone.utc):%H%M%S}_{uuid4().hex[:8]}.{suffix}"
        temp = target.with_suffix(target.suffix + ".part")
        try:
            temp.write_bytes(content)
            os.replace(temp, target)
        finally:
            temp.unlink(missing_ok=True)
        return target

    def save_records(self, root: str, source: str, records: Any, fmt: str) -> Path:
        print("save_records start")
        folder = self.directory(root, source)
        print("folder folder 1")
        print(folder)
        if fmt == "json":
            return self.save_bytes(root, source, json.dumps(records, ensure_ascii=False, indent=2, default=str).encode(), "json")
        frame = pd.json_normalize(records if isinstance(records, list) else [records])
        folder = self.directory(root, source)
        print("folder folder 2")
        print(folder)
        print("target target")
        target = folder / f"{datetime.now(timezone.utc):%H%M%S}_{uuid4().hex[:8]}.{fmt}"
        temp = target.with_name(target.name + ".part")
        try:
            if fmt == "csv": frame.to_csv(temp, index=False)
            elif fmt == "parquet": frame.to_parquet(temp, index=False)
            else: raise ValueError(f"Format inconnu: {fmt}")
            os.replace(temp, target)
        except Exception as inst:
            print(inst)
        finally: temp.unlink(missing_ok=True)
        return target
