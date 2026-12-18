"""Framework d'extraction Web configurable."""
from .CsvDownloader_Extractor import CsvDownloader
from .Api_Extractor import ApiExtractor
from .WebScraper_Extractor import  WebScraper
from .factory import ExtractorFactory
from .orchestrator import Orchestrator
__all__ = ["ApiExtractor", "CsvDownloader", "WebScraper", "ExtractorFactory", "Orchestrator"]
