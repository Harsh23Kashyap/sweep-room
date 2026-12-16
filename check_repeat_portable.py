"""Cross-platform reproduction: float tolerance1e-10, exact discrete evidence."""
from pathlib import Path
import json,os,numpy as np
root=Path('results');fresh=Path('repeat');maximum=0.;floating=0;files=0

def values(a,b,path):
    global maximum,floating
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),path
        for k in a:values(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):values(x,y,path+'/'+str(i))
    elif isinstance(a,float):
        assert isinstance(b,(float,int)),path;diff=abs(a-b);maximum=max(maximum,diff);floating+=1;assert diff<=1e-10,(path,diff)
    else:assert type(a)==type(b) and a==b,path

def array(a,b,path):
    global maximum,floating
    assert a.dtype==b.dtype and a.shape==b.shape,path
    if a.dtype.names:
        for k in a.dtype.names:array(a[k],b[k],path+'/'+k)
    elif a.dtype.kind=='f':
        assert np.array_equal(np.isnan(a),np.isnan(b)),path;delta=np.abs(a-b);diff=float(np.nanmax(delta)) if a.size else 0.;maximum=max(maximum,diff);floating+=a.size;assert np.allclose(a,b,atol=1e-10,rtol=0,equal_nan=True),(path,diff)
    else:assert np.array_equal(a,b),path

for p in sorted(root.rglob('*')):
    if not p.is_file() or p.name in ['summary.json','VALIDATION.json']:continue
    name=p.relative_to(root);q=fresh/name;assert q.exists(),str(name);files+=1
    if p.suffix=='.npy':array(np.load(p,allow_pickle=False),np.load(q,allow_pickle=False),str(name))
    elif p.suffix=='.json':values(json.loads(p.read_text()),json.loads(q.read_text()),str(name))
    else:assert p.read_bytes()==q.read_bytes(),str(name)
report={'passed':True,'files':files,'float_values':int(floating),'maximum_absolute_difference':maximum,'absolute_tolerance':1e-10,'discrete_and_masks':'exact','input_hashes':'checked independently','execution_context':'GitHub Actions' if os.environ.get('GITHUB_ACTIONS') else 'local'}
Path('REPRODUCTION_PORTABLE.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
