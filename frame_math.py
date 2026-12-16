"""Angular-frame bounds. No antenna synthesis or capacity computation."""
import math
from statistics import NormalDist
import numpy as np
P=.97
VAR=np.array([2.,10.,5.])

def extrema(a,b,c,horizon):
    end=a+horizon*b+.5*horizon*horizon*c
    lo=np.minimum(a,end);hi=np.maximum(a,end)
    vertex=np.divide(-b,c,out=np.zeros_like(np.broadcast_arrays(b,c)[0],dtype=float),where=c!=0)
    valid=(c!=0)&(vertex>0)&(vertex<horizon)
    value=a+b*vertex+.5*c*vertex*vertex
    return np.where(valid,np.minimum(lo,value),lo),np.where(valid,np.maximum(hi,value),hi)

def variance(t):return VAR[0]+t*t*VAR[1]+t**4*VAR[2]/4

def chi3_cdf(x):return math.erf(math.sqrt(x/2))-math.sqrt(2*x/math.pi)*math.exp(-x/2)

def chi3_radius(probability):
    lo=0.;hi=128.
    for _ in range(100):
        mid=(lo+hi)/2
        if chi3_cdf(mid)<probability:lo=mid
        else:hi=mid
    return math.sqrt((lo+hi)/2)

def common_bounds(lower,upper):
    center=(lower+upper)/2;half=np.max((upper-lower)/2,axis=-1,keepdims=True)
    return center-half,center+half

def bounds(mean,horizon,method,users,q_cal=None):
    mean=np.asarray(mean);a,b,c=mean[...,0],mean[...,1],mean[...,2]
    if method=='source':
        t=np.arange(1,101)*horizon/100
        prediction=a[...,None]+b[...,None]*t+.5*c[...,None]*t*t
        pad=NormalDist().inv_cdf((1+P)/2)*np.sqrt(variance(t))
        return common_bounds(np.min(prediction-pad,axis=-1),np.max(prediction+pad,axis=-1))
    low,high=extrema(a,b,c,horizon)
    if method=='box':
        q=NormalDist().inv_cdf(1-(1-P)/(2*3*users))
        pad=q*(math.sqrt(2)+horizon*math.sqrt(10)+.5*horizon*horizon*math.sqrt(5))
    elif method=='ellipsoid':pad=chi3_radius(1-(1-P)/users)*math.sqrt(variance(horizon))
    elif method=='calibrated':pad=q_cal*math.sqrt(variance(horizon))
    else:raise ValueError(method)
    return common_bounds(low-pad,high+pad)

def rank_quantile(scores):
    values=np.sort(np.asarray(scores));rank=math.ceil((len(values)+1)*P)
    if rank>len(values):return math.inf,rank
    return max(0.,float(values[rank-1])),rank

def wilson(successes,total):
    z=NormalDist().inv_cdf(.975);p=successes/total;den=1+z*z/total
    center=(p+z*z/(2*total))/den
    radius=z*math.sqrt(p*(1-p)/total+z*z/(4*total*total))/den
    return [center-radius,center+radius]
