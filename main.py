from web_extractor.config import load_configs
from web_extractor.factory import ExtractorFactory
from web_extractor.orchestrator import Orchestrator


#cfg = load_configs('configs/scraper.yaml')[0]
#print(cfg)
#result = ExtractorFactory.create(cfg).extract()
#print(result.path, result.count)
report = Orchestrator(load_configs('configs')).run(parallel=False)
print(report['run_id'])
print('End')

