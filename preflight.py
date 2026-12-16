from pathlib import Path
import json,math
from statistics import NormalDist
import numpy as np
from frame_math import extrema,bounds,chi3_radius,chi3_cdf,rank_quantile
# Independent polynomial evaluation/vertex enumeration, plus dense containment.
rng=np.random.default_rng(61973);worst=0.
for horizon in [.02,.16,1.]:
    coefficients=rng.normal(size=(500,3))
    low,high=extrema(*coefficients.T,horizon)
    for i,(a,b,c) in enumerate(coefficients):
        ts=[0.,horizon]
        if c and 0 < -b/c < horizon:ts.append(-b/c)
        values=[a+b*t+c*t*t/2 for t in ts]
        worst=max(worst,abs(low[i]-min(values)),abs(high[i]-max(values)))
        assert np.allclose([low[i],high[i]],[min(values),max(values)],rtol=0,atol=1e-12)
        dense=np.polyval([c/2,b,a],np.linspace(0,horizon,1001))
        assert dense.min()>=low[i]-1e-12 and dense.max()<=high[i]+1e-12
for probability in [.97,.99,1-.03/8]:
    q=chi3_radius(probability);assert abs(chi3_cdf(q*q)-probability)<1e-13
for n in [3,100,32768]:
    q,k=rank_quantile(np.arange(n,dtype=float))
    assert (math.isinf(q) if k>n else q==k-1)
# Causal polynomial fit recovers angle, velocity and acceleration.
past=np.arange(-20,1)*.004;design=np.column_stack([np.ones(21),past,past**2/2])
truth=np.array([15.,60.,3.]);fit=np.linalg.lstsq(design,design@truth,rcond=None)[0]
assert np.max(np.abs(fit-truth))<1e-9
# Continuous extrema include a genuine interior peak.
a=np.array([0.]);b=np.array([1.]);c=np.array([-10.]);lo,hi=extrema(a,b,c,.16)
assert abs(hi[0]-.05)<1e-15
batch=np.array([[[0.,0.,0.]],[[0.,80.,0.]]]);bl,bh=bounds(batch,.16,'source',1)
assert bl.shape==(2,1) and bh.shape==(2,1) and (bh[1]-bl[1])>(bh[0]-bl[0])
report={'passed':True,'random_polynomial_checks':1500,'max_extrema_difference':worst,'chi3_closed_form_cdf_checks':3,'causal_fit_max_error':float(np.max(np.abs(fit-truth))),'known_interior_peak':.05,'scope':'Frame/anchor arithmetic; no hardware or radio capacity.'}
Path('PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
