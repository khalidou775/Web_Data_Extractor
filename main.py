from web_extractor.config import load_configs
from web_extractor.factory import ExtractorFactory
from web_extractor.orchestrator import Orchestrator

from pathlib import Path
from datetime import datetime, timezone


def directory(root: str, source: str) -> Path:
    folder = (
        Path(root)
        / source
        / datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )

    folder.mkdir(parents=True, exist_ok=True)

    return folder


# Créer le dossier
folder = directory("data", "api")

# Créer un fichier texte
file_path = folder / "exempleXX.txt"

file_path.write_text(
    "Bonjour ! Ce fichier a été créé par GitHub Actions. XXX",
    encoding="utf-8"
)

print(f"Fichier créé : {file_path}")

cfg = load_configs('configs/scraper.yaml')[0]
print(cfg)
result = ExtractorFactory.create(cfg).extract()
#print(result.path, result.count)
#report = Orchestrator(load_configs('configs')).run(parallel=False)
#print(report['run_id'])


