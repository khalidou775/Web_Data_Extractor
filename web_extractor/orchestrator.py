"""Orchestration isolée par source, séquentielle ou parallèle."""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from .config import SourceConfig
from .factory import ExtractorFactory
from .logging_utils import SafeLogger

class Orchestrator:
    """Exécute les sources activées et écrit un rapport JSON."""
    def __init__(self, configs: list[SourceConfig], report_dir: str = "reports"):
        self.configs = configs
        self.report_dir = Path(report_dir)
        self.log = SafeLogger(__name__)

    def _run_one(self, cfg: SourceConfig) -> dict:
        try:
            result = ExtractorFactory.create(cfg).extract()
            self.log.info(f"Extraction réussie: {cfg.name}")
            return {"source": cfg.name, "type": cfg.type, "status": "success", "path": result.path, "count": result.count, "metadata": result.metadata}
        except Exception as exc:
            self.log.error(f"Extraction échouée: {cfg.name} ({type(exc).__name__})")
            return {"source": cfg.name, "type": cfg.type, "status": "failed", "error_type": type(exc).__name__, "message": "Consulter la configuration et la connectivité de cette source"}

    def run(self, parallel: bool = False, max_workers: int = 4) -> dict:
        """Retourne un rapport horodaté, même si certaines sources échouent."""
        run_id = uuid4().hex
        started = datetime.now(timezone.utc).isoformat()
        active = [cfg for cfg in self.configs if cfg.enabled]
        if parallel and active:
            with ThreadPoolExecutor(max_workers=max(1, min(max_workers, 32))) as pool:
                futures = {pool.submit(self._run_one, cfg): cfg for cfg in active}
                results = [future.result() for future in as_completed(futures)]
        else: results = [self._run_one(cfg) for cfg in active]
        report = {"run_id": run_id, "started_at": started, "finished_at": datetime.now(timezone.utc).isoformat(), "results": results, "success": sum(r["status"] == "success" for r in results), "failed": sum(r["status"] == "failed" for r in results)}
        self.report_dir.mkdir(parents=True, exist_ok=True)
        (self.report_dir / f"{run_id}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report
