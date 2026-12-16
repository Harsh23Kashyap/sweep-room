"""Summarize saved outcomes; participant-cluster rather than window-IID inference."""
import argparse,json
from pathlib import Path
import numpy as np
METHODS=['source','box','ellipsoid','calibrated']
def analyse(root):
    models=json.loads((root/'model.json').read_text());gaussian=[r for r in models if r['family']=='gaussian']
    reductions=[1-r['methods']['calibrated']['common_width']/r['methods']['box']['common_width'] for r in gaussian]
    frames=np.load(root/'recorded-frames.npy',allow_pickle=False);held=frames[frames['user']%3==0];rows=[];primary=None
    for horizon in [.02,.16]:
        subset=held[held['horizon']==horizon];users=sorted(set(map(int,subset['user'])));per_user=[]
        for user in users:
            f=subset[subset['user']==user]
            per_user.append({'user':user,'windows':len(f),'methods':{m:{'coverage':float(f['covered'][:,i].mean()),'mean_width_degrees':float(f['width'][:,i].mean())} for i,m in enumerate(METHODS)},'calibrated_minus_source_degrees':float((f['width'][:,3]-f['width'][:,0]).mean())})
        differences=np.array([r['calibrated_minus_source_degrees'] for r in per_user]);rng=np.random.default_rng(8172);boot=differences[rng.integers(0,len(users),(10000,len(users)))].mean(axis=1)
        item={'horizon':horizon,'heldout_users':users,'windows':len(subset),'participants':per_user,'methods':{m:{'participant_macro_coverage':float(np.mean([r['methods'][m]['coverage'] for r in per_user])),'participant_macro_width_degrees':float(np.mean([r['methods'][m]['mean_width_degrees'] for r in per_user]))} for m in METHODS},'calibrated_minus_source_degrees':float(differences.mean()),'participant_cluster_bootstrap95':np.quantile(boot,[.025,.975]).tolist(),'source_calibrated_paired':{'fix':int(np.sum((subset['covered'][:,0]==0)&(subset['covered'][:,3]==1))),'loss':int(np.sum((subset['covered'][:,0]==1)&(subset['covered'][:,3]==0)))},'applications':{app:{'windows':int(np.sum(subset['app']==app)),'methods':{m:{'coverage':float(subset['covered'][subset['app']==app,i].mean()),'width_degrees':float(subset['width'][subset['app']==app,i].mean())} for i,m in enumerate(METHODS)}} for app in ['hl','wr','pw']}}
        rows.append(item)
        if horizon==.16:primary=item
    summary={'model':{'scenarios':len(gaussian),'gaussian_test_frames':len(gaussian)*65536,'primary_mean_relative_width_reduction_vs_box':float(np.mean(reductions)),'gaussian_coverage_range':{m:[min(r['methods'][m]['coverage'] for r in gaussian),max(r['methods'][m]['coverage'] for r in gaussian)] for m in METHODS},'shift_coverage_range':{m:[min(r['methods'][m]['coverage'] for r in models if r['family']!='gaussian'),max(r['methods'][m]['coverage'] for r in models if r['family']!='gaussian')] for m in METHODS}},'recorded':rows,'recorded_primary':primary,'limitations':['Authored Gaussian model and variance-matched Student-t shift are not radio experiments.','Recorded windows are dependent and the angle uses a hypothetical base station.','No 97% new-person conformal guarantee; no radio, capacity, hardware or throughput claim.']}
    (root/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'model_primary':summary['model']['primary_mean_relative_width_reduction_vs_box'],'recorded_primary':{k:primary[k] for k in ['windows','calibrated_minus_source_degrees','participant_cluster_bootstrap95','methods']}},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');analyse(Path(p.parse_args().out))
