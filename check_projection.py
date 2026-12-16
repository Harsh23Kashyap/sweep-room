import json
from pathlib import Path
p=json.loads(Path('site/study.json').read_text())
for key,name in [('summary','summary'),('model','model'),('recorded','recorded-examples'),('model_examples','model-examples'),('ledger','recorded-ledger'),('calibration','recorded-calibration')]:assert p[key]==json.loads(Path('results',name+'.json').read_text()),key
print('All projected records match preserved scientific outputs.')
