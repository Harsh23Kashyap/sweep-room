from pathlib import Path
import hashlib,json,os
first=Path('results');second=Path('repeat');files=sorted(p.relative_to(first) for p in first.rglob('*') if p.is_file() and p.name not in ['VALIDATION.json','summary.json'])
for name in files:assert (first/name).read_bytes()==(second/name).read_bytes(),str(name)
report={'passed':True,'comparison':'All first-collection output bytes equal fresh collection','files':len(files),'execution_context':'GitHub Actions' if os.environ.get('GITHUB_ACTIONS') else 'local','hashes':{str(n):hashlib.sha256((first/n).read_bytes()).hexdigest() for n in files}}
Path('REPRODUCTION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='hashes'}))
