"""Chargement et validation des configurations YAML."""
import os
from pathlib import Path
from typing import Any, Literal
import yaml
from pydantic import BaseModel, Field, model_validator

class SourceConfig(BaseModel):
    name: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
    type: Literal["api", "csv", "scraper"]
    url: str = Field(pattern=r"^https?://")
    enabled: bool = True
    timeout: float = Field(default=30, gt=0, le=300)
    retries: int = Field(default=3, ge=1, le=10)
    output_dir: str = "data"
    output_format: Literal["json", "csv", "parquet"] = "json"
    headers: dict[str, str] = Field(default_factory=dict)
    params: dict[str, Any] = Field(default_factory=dict)
    auth: dict[str, Any] = Field(default_factory=dict)
    options: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_type(self):
        if self.type == "scraper" and not self.options.get("fields"):
            raise ValueError("scraper: options.fields requis")
        return self

def resolve_env(value: Any) -> Any:
    """Résout uniquement les références ${ENV:VARIABLE}; échoue si absentes."""
    if isinstance(value, str) and value.startswith("${ENV:") and value.endswith("}"):
        key = value[6:-1]
        if key not in os.environ: raise ValueError(f"Variable d'environnement manquante: {key}")
        return os.environ[key]
    if isinstance(value, dict): return {k: resolve_env(v) for k,v in value.items()}
    if isinstance(value, list): return [resolve_env(v) for v in value]
    return value

def load_configs(path: str | Path) -> list[SourceConfig]:
    """Charge un fichier ou tous les YAML d'un dossier."""
    path = Path(path)
    files = sorted([*path.glob("*.yaml"), *path.glob("*.yml")]) if path.is_dir() else [path]
    if not files: raise FileNotFoundError(f"Aucune configuration dans {path}")
    configs = []
    for file in files:
        data = yaml.safe_load(file.read_text(encoding="utf-8"))
        if isinstance(data, list): configs.extend(SourceConfig.model_validate(resolve_env(x)) for x in data)
        else: configs.append(SourceConfig.model_validate(resolve_env(data)))
    names = [x.name for x in configs]
    if len(names) != len(set(names)): raise ValueError("Noms de sources dupliqués")
    return configs
