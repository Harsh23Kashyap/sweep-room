"""Independent saved-output checker. Does not import the collector or frame_math."""
import argparse,csv,hashlib,json,math
from pathlib import Path
from statistics import NormalDist
import numpy as np
M=['source','box','ellipsoid','calibrated'];V=np.array([2.,10.,5.]);P=.97

def extrema(c,T):
    a,b,d=np.moveaxis(c,-1,0);end=a+b*T+d*T*T/2
    vertex=np.divide(-b,d,out=np.zeros_like(b),where=d!=0);inside=(d!=0)&(vertex>0)&(vertex<T)
    value=a+b*vertex+d*vertex**2/2
    return np.minimum(a,np.minimum(end,np.where(inside,value,np.inf))),np.maximum(a,np.maximum(end,np.where(inside,value,-np.inf)))

def radius(U):
    l,h=0.,12.
    for _ in range(120):
        r=(l+h)/2;cdf=math.erf(r/math.sqrt(2))-math.sqrt(2/math.pi)*r*math.exp(-r*r/2)
        if cdf<1-.03/U:l=r
        else:h=r
    return (l+h)/2

def limits(c,T,q,U):
    z=NormalDist().inv_cdf(.985);grid=np.arange(1,101)*T/100;sd=math.sqrt(2+10*T*T+5*T**4/4)
    y=c[...,0,None]+c[...,1,None]*grid+c[...,2,None]*grid**2/2;v=2+10*grid**2+5*grid**4/4
    lo,hi=extrema(c,T);padding=[None,NormalDist().inv_cdf(1-.03/(6*U))*(math.sqrt(2)+T*math.sqrt(10)+T*T*math.sqrt(5)/2),radius(U)*sd,q*sd];result=[]
    for i in range(4):
        left=(y-z*np.sqrt(v)).min(axis=-1) if i==0 else lo-padding[i]
        right=(y+z*np.sqrt(v)).max(axis=-1) if i==0 else hi+padding[i]
        center=(left+right)/2;half=((right-left)/2).max(axis=-1,keepdims=True)
        result.append(np.stack([center-half,center+half],axis=-1))
    return np.stack(result,axis=-3)

def main(root):
    for name,digest in json.loads(Path('INPUT_SEALS.json').read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
    models=json.loads((root/'model.json').read_text());maximum=0.;checks=0
    for si,base in enumerate(models[::2]):
        U,T,velocity=base['users'],base['horizon'],base['velocity'];mean=np.zeros((U,3));mean[:,0]=np.linspace(-40,40,U) if U>1 else 0;mean[:,1]=velocity
        seed=20261216+1000*si;low,high=extrema(mean,T);sd=math.sqrt(2+10*T*T+5*T**4/4)
        c=mean+np.random.default_rng(seed).normal(size=(32768,U,3))*np.sqrt(V);cl,ch=extrema(c,T);scores=np.maximum(ch-high,low-cl).max(axis=1)/sd
        saved=np.load(root/'calibration'/f"{base['scenario']}.npy",allow_pickle=False);assert np.allclose(scores,saved,atol=1e-10,rtol=0)
        rank=math.ceil((32768+1)*.97);q=max(0.,np.sort(scores)[rank-1]);assert abs(q-base['q_calibrated'])<1e-10
        bounds=limits(mean,T,q,U)
        for offset,family in [(1,'gaussian'),(2,'student-t3-shift')]:
            row=models[2*si+offset-1];assert row['family']==family
            rng=np.random.default_rng(seed+offset);errors=rng.normal(size=(65536,U,3)) if offset==1 else rng.standard_t(3,(65536,U,3))/math.sqrt(3)
            a,b=extrema(mean+errors*np.sqrt(V),T)
            for mi,m in enumerate(M):
                difference=float(np.max(np.abs(bounds[mi]-np.array(row['bounds'][m]))));maximum=max(maximum,difference);assert difference<1e-10
                expected=((a>=bounds[mi,:,0]-1e-10)&(b<=bounds[mi,:,1]+1e-10)).all(axis=1)
                body=(root/row['methods'][m]['mask_file']).read_bytes();actual=np.unpackbits(np.frombuffer(body,dtype='u1'),bitorder='little')[:65536].astype(bool)
                assert np.array_equal(actual,expected);assert int(expected.sum())==row['methods'][m]['covered'];assert hashlib.sha256(body).hexdigest()==row['methods'][m]['mask_sha256'];checks+=65536
    xy=np.load('data/head_xy.npy',allow_pickle=False);time=np.load('data/time.npy',allow_pickle=False);frames=np.load(root/'recorded-frames.npy',allow_pickle=False)
    intervals={}
    with Path('data/continuous_intervals.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if int(r['scene'])==1 and r['device']=='hmd':intervals.setdefault((int(r['user']),r['application']),[]).append((float(r['start']),float(r['end'])))
    total=0;h=np.arange(-20,1)*.004;design=np.column_stack([np.ones(21),h,h*h/2]);recal={}
    for T in [.02,.16]:
        f=frames[(frames['horizon']==T)&(frames['user']%3!=0)];sd=math.sqrt(2+10*T*T+5*T**4/4);scores=np.maximum(f['observed'][:,1]-f['mean'][:,1],f['mean'][:,0]-f['observed'][:,0])/sd
        recal[T]=max(0.,float(np.sort(scores)[math.ceil((len(scores)+1)*.97)-1]))
    for user in range(1,34):
        for ai,app in enumerate(['hl','wr','pw']):
            for T in [.02,.16]:
                nf=round(T/.004);expected_origins=[]
                for o in range(20,15001-nf,50):
                    pos=xy[user-1,ai,o-20:o+nf+1]
                    if np.isfinite(pos).all() and any(time[o-20]>=l-1e-8 and time[o+nf]<=r+1e-8 for l,r in intervals.get((user,app),[])):expected_origins.append(o)
                group=frames[(frames['user']==user)&(frames['app']==app)&(frames['horizon']==T)];assert np.array_equal(group['origin'],expected_origins);total+=len(group)
                if not len(group):continue
                indices=group['origin'][:,None]+np.arange(-20,nf+1)[None,:];pos=xy[user-1,ai,indices];angles=np.rad2deg(np.unwrap(np.arctan2(pos[:,:,1],3-pos[:,:,0]),axis=1));coeff=np.linalg.lstsq(design,angles[:,:21].T,rcond=None)[0].T
                assert np.allclose(coeff,group['coeff'],atol=1e-8,rtol=0);minimum,maximum_angle=extrema(coeff,T);assert np.allclose(group['mean'],np.column_stack([minimum,maximum_angle]),atol=1e-9,rtol=0)
                observed=np.column_stack([angles[:,20:].min(axis=1),angles[:,20:].max(axis=1)]);assert np.allclose(observed,group['observed'],atol=1e-10,rtol=0)
                bound=limits(coeff[:,None,:],T,recal[T],1)[:,:,0,:];assert np.allclose(bound,group['bounds'],atol=1e-8,rtol=0)
                covers=(observed[:,None,0]>=group['bounds'][:,:,0]-1e-10)&(observed[:,None,1]<=group['bounds'][:,:,1]+1e-10);assert np.array_equal(covers,group['covered']);assert np.array_equal(group['width'],group['bounds'][:,:,1]-group['bounds'][:,:,0])
    assert total==len(frames)
    report={'passed':True,'recorded_observation_absolute_tolerance':1e-10,'model_binary_decisions':checks,'model_max_bound_difference':maximum,'recorded_windows':len(frames),'input_hashes_verified':True,'independence':'No collector or math-helper imports. Independent extrema, quantiles, causal least-squares, eligibility and saved coverage checks.'};Path('VALIDATION_PORTABLE.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');main(Path(p.parse_args().out))
