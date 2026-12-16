from pathlib import Path
import hashlib,json,shutil
root=Path(__file__).resolve().parents[1];out=root/'_site';out.mkdir(exist_ok=True)
files={}
for name in ['index.html','app.mjs','study.json']:
    source=root/'site'/name;target=out/name;shutil.copy2(source,target);files[name]=hashlib.sha256(target.read_bytes()).hexdigest()
(out/'publication-manifest.json').write_text(json.dumps({'files':files},indent=2)+'\n')
print('Built3runtime files and publication manifest.')
