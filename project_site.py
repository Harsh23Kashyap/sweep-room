from pathlib import Path
import json
out={'summary':json.loads(Path('results/summary.json').read_text()),'model':json.loads(Path('results/model.json').read_text()),'recorded':json.loads(Path('results/recorded-examples.json').read_text()),'model_examples':json.loads(Path('results/model-examples.json').read_text()),'ledger':json.loads(Path('results/recorded-ledger.json').read_text()),'calibration':json.loads(Path('results/recorded-calibration.json').read_text())}
Path('site/study.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
print('Projected saved model and recorded cases; no live radio inference.')
