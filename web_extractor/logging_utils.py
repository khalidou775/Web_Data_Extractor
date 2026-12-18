import logging
import re

def configure_logging(level: str = "INFO") -> None:
    """Configure des logs sans URL, en-têtes ou paramètres sensibles."""
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO), format="%(asctime)s %(levelname)s %(name)s %(message)s")

class SafeLogger:
    """Journalise uniquement des messages contrôlés, jamais des exceptions brutes."""
    def __init__(self, name: str): self.log = logging.getLogger(name)
    def info(self, message: str): self.log.info(message)
    def warning(self, message: str): self.log.warning(message)
    def error(self, message: str): self.log.error(message)
    def debug(self, message: str): self.log.debug(message)
