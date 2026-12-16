"""Frozen framewise angular coverage study; no radio or capacity simulation."""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
from frame_math import P,VAR,extrema,variance,bounds,rank_quantile,wilson
METHODS=['source','box','ellipsoid','calibrated']
N_CAL=32768
N_TEST=65536
DTYPE=np.dtype([('user','i4'),('app','U2'),('horizon','f8'),('origin','i4'),('coeff','f8',(3,)),('mean','f8',(2,)),('observed','f8',(2,)),('bounds','f8',(4,2)),('covered','u1',(4,)),('width','f8',(4,))])

def dump(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')

def make_model(out):
    rows=[];examples=[];scenario=0;(out/'model-masks').mkdir(exist_ok=True);(out/'calibration').mkdir(exist_ok=True)
    for users in [1,3,8]:
        for horizon in [.02,.16]:
            for velocity in [0.,40.,80.]:
                uid=f'model-u{users}-t{round(1000*horizon)}-v{round(velocity)}'
                seed=20261216+1000*scenario;scenario+=1
                mean=np.zeros((users,3));mean[:,0]=np.linspace(-40,40,users) if users>1 else 0;mean[:,1]=velocity
                mu_low,mu_high=extrema(*mean.T,horizon);sd=math.sqrt(variance(horizon))
                calibration=mean+np.random.default_rng(seed).standard_normal((N_CAL,users,3))*np.sqrt(VAR)
                cl,ch=extrema(calibration[:,:,0],calibration[:,:,1],calibration[:,:,2],horizon)
                scores=np.max(np.maximum(ch-mu_high,mu_low-cl),axis=1)/sd
                q,rank=rank_quantile(scores);np.save(out/'calibration'/f'{uid}.npy',scores,allow_pickle=False)
                limits={m:np.stack(bounds(mean,horizon,m,users,q),axis=-1) for m in METHODS}
                for family in ['gaussian','student-t3-shift']:
                    rng=np.random.default_rng(seed+(1 if family=='gaussian' else 2))
                    z=rng.standard_normal((N_TEST,users,3)) if family=='gaussian' else rng.standard_t(3,(N_TEST,users,3))/math.sqrt(3)
                    coefficients=mean+z*np.sqrt(VAR)
                    low,high=extrema(coefficients[:,:,0],coefficients[:,:,1],coefficients[:,:,2],horizon)
                    covers={m:np.all((low>=limits[m][:,0]-1e-10)&(high<=limits[m][:,1]+1e-10),axis=1) for m in METHODS}
                    result={'id':uid+'-'+family,'scenario':uid,'family':family,'users':users,'horizon':horizon,'velocity':velocity,'seed':seed,'calibration_frames':N_CAL,'test_frames':N_TEST,'q_calibrated':q,'rank':rank,'bounds':{m:limits[m].tolist() for m in METHODS},'methods':{}}
                    for m in METHODS:
                        mask=np.packbits(covers[m],bitorder='little').tobytes();name=f'{uid}-{family}-{m}.bin';(out/'model-masks'/name).write_bytes(mask)
                        count=int(np.sum(covers[m]));result['methods'][m]={'covered':count,'coverage':count/N_TEST,'wilson95':wilson(count,N_TEST),'common_width':float(limits[m][0,1]-limits[m][0,0]),'mask_file':'model-masks/'+name,'mask_sha256':hashlib.sha256(mask).hexdigest()}
                    result['paired_source_calibrated']={'fix':int(np.sum(~covers['source']&covers['calibrated'])),'loss':int(np.sum(covers['source']&~covers['calibrated']))}
                    rows.append(result)
                    indices=list(range(8))
                    for m in METHODS:
                        failures=np.flatnonzero(~covers[m])
                        if len(failures):indices.append(int(failures[0]))
                    for index in sorted(set(indices)):
                        examples.append({'id':result['id']+f'-frame{index}','kind':'model','condition':result['id'],'users':users,'horizon':horizon,'family':family,'coefficients':coefficients[index].tolist(),'mean_coefficients':mean.tolist(),'bounds':result['bounds'],'covered':{m:bool(covers[m][index]) for m in METHODS}})
                print('Collected model scenario',uid,flush=True)
    dump(out/'model.json',rows);dump(out/'model-examples.json',examples)

def intervals():
    result={}
    with Path('data/continuous_intervals.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            if int(row['scene'])==1 and row['device']=='hmd':result.setdefault((int(row['user']),row['application']),[]).append((float(row['start']),float(row['end'])))
    return result

def make_recorded(out):
    xy=np.load('data/head_xy.npy',allow_pickle=False);time=np.load('data/time.npy',allow_pickle=False)
    assert xy.shape==(33,3,15001,2) and np.max(np.abs(time-np.arange(15001)*.004))<1e-8
    ci=intervals();past=np.arange(-20,1)*.004;design=np.column_stack([np.ones(21),past,past*past/2]);pinv=np.linalg.pinv(design)
    groups=[];ledger=[]
    for user in range(1,34):
        for ai,app in enumerate(['hl','wr','pw']):
            for horizon in [.02,.16]:
                nf=round(horizon/.004);origins=np.arange(20,15001-nf,50,dtype=int)
                span=origins[:,None]+np.arange(-20,nf+1)[None,:]
                pos=xy[user-1,ai,span]
                finite=np.isfinite(pos).all(axis=(1,2))
                continuous=np.array([any(time[o-20]>=start-1e-8 and time[o+nf]<=end+1e-8 for start,end in ci.get((user,app),[])) for o in origins])
                ok=finite&continuous;chosen=origins[ok]
                ledger.append({'user':user,'app':app,'horizon':horizon,'candidate_windows':len(origins),'eligible_windows':int(np.sum(ok)),'nonfinite':int(np.sum(~finite)),'outside_continuous_interval':int(np.sum(~continuous))})
                if not len(chosen):continue
                selected=pos[ok]
                angle=np.rad2deg(np.unwrap(np.arctan2(selected[:,:,1],3-selected[:,:,0]),axis=1))
                history=angle[:,:21];future=angle[:,20:];coeff=history@pinv.T
                # Future observations cannot alter the unwrapped past or fitted predictor.
                history_only=np.rad2deg(np.unwrap(np.arctan2(selected[:,:21,1],3-selected[:,:21,0]),axis=1))
                assert np.max(np.abs(history-history_only))==0
                mean_low,mean_high=extrema(*coeff.T,horizon)
                observed_low=future.min(axis=1);observed_high=future.max(axis=1)
                rows=np.zeros(len(chosen),dtype=DTYPE);rows['user']=user;rows['app']=app;rows['horizon']=horizon;rows['origin']=chosen;rows['coeff']=coeff;rows['mean']=np.column_stack([mean_low,mean_high]);rows['observed']=np.column_stack([observed_low,observed_high])
                for mi,m in enumerate(METHODS[:3]):
                    low,high=bounds(coeff[:,None,:],horizon,m,1)
                    rows['bounds'][:,mi]=np.column_stack([low[:,0],high[:,0]])
                groups.append(rows)
    frames=np.concatenate(groups);thresholds=[]
    for horizon in [.02,.16]:
        train=(frames['horizon']==horizon)&(frames['user']%3!=0)
        scores=np.maximum(frames['observed'][train,1]-frames['mean'][train,1],frames['mean'][train,0]-frames['observed'][train,0])/math.sqrt(variance(horizon))
        q,rank=rank_quantile(scores);assert math.isfinite(q),'Insufficient calibration data'
        thresholds.append({'horizon':horizon,'q':q,'rank':rank,'calibration_windows':len(scores),'calibration_users':sorted(set(int(u) for u in frames['user'][train])),'scope':'Pooled dependent calibration windows; no real-person97%conformal guarantee.'})
        np.save(out/'calibration'/f'recorded-t{round(horizon*1000)}.npy',scores,allow_pickle=False)
        mask=frames['horizon']==horizon;pad=q*math.sqrt(variance(horizon));frames['bounds'][mask,3,0]=frames['mean'][mask,0]-pad;frames['bounds'][mask,3,1]=frames['mean'][mask,1]+pad
    frames['covered']=(frames['observed'][:,None,0]>=frames['bounds'][:,:,0]-1e-10)&(frames['observed'][:,None,1]<=frames['bounds'][:,:,1]+1e-10)
    frames['width']=frames['bounds'][:,:,1]-frames['bounds'][:,:,0]
    np.save(out/'recorded-frames.npy',frames,allow_pickle=False);dump(out/'recorded-calibration.json',thresholds);dump(out/'recorded-ledger.json',ledger)
    examples=[]
    for app in ['hl','wr','pw']:
        for horizon in [.02,.16]:
            idx=np.flatnonzero((frames['user']%3==0)&(frames['app']==app)&(frames['horizon']==horizon));indices=list(idx[:8]);categories={}
            for name,condition in [('source-fail-calibrated-pass',(~frames['covered'][:,0].astype(bool))&frames['covered'][:,3].astype(bool)),('source-pass-calibrated-fail',frames['covered'][:,0].astype(bool)&(~frames['covered'][:,3].astype(bool))),('both-fail',(~frames['covered'][:,0].astype(bool))&(~frames['covered'][:,3].astype(bool))),('both-pass',frames['covered'][:,0].astype(bool)&frames['covered'][:,3].astype(bool))]:
                matches=idx[condition[idx]];categories[name]=int(matches[0]) if len(matches) else None
                if len(matches):indices.append(int(matches[0]))
            for i in sorted(set(indices)):
                row=frames[i];u=int(row['user']);origin=int(row['origin']);nf=round(horizon/.004);ai=['hl','wr','pw'].index(app)
                selected=xy[u-1,ai,origin-20:origin+nf+1];angles=np.rad2deg(np.unwrap(np.arctan2(selected[:,1],3-selected[:,0])))
                examples.append({'id':f'recorded-u{u}-{app}-t{round(horizon*1000)}-i{origin}','kind':'recorded','user':u,'app':app,'horizon':horizon,'origin_seconds':float(time[origin]),'times':(np.arange(nf+1)*.004).tolist(),'observed_angles':angles[20:].tolist(),'history_angles':angles[:21].tolist(),'history_times':past.tolist(),'mean_coefficients':row['coeff'].tolist(),'bounds':{m:row['bounds'][mi].tolist() for mi,m in enumerate(METHODS)},'covered':{m:bool(row['covered'][mi]) for mi,m in enumerate(METHODS)},'position_xy':selected[20:].tolist(),'selection_categories':[name for name,index in categories.items() if index==i]})
            if not len(idx):examples.append({'kind':'unavailable','app':app,'horizon':horizon,'reason':'No eligible heldout windows'})
    dump(out/'recorded-examples.json',examples);print('Collected recorded windows; no summaries inspected.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    make_model(out);make_recorded(out);print('Collection terminal.',flush=True)
