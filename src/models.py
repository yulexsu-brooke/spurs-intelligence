import numpy as np
import pandas as pd

FEATURES=['progression','retention','defending','creation']

def percentiles(df):
    return df[FEATURES].rank(pct=True)*100

def fit_scores(X, weights):
    w=np.asarray(weights,dtype=float)
    if np.any(w<0) or w.sum()==0: raise ValueError('Positive total weight required')
    return np.asarray(X) @ (w/w.sum())

def cosine(X, target):
    X=np.asarray(X,dtype=float); target=np.asarray(target,dtype=float)
    den=np.linalg.norm(X,axis=1)*np.linalg.norm(target)
    return np.divide(X@target,den,out=np.zeros(len(X)),where=den>0)

def spectral_centrality(A):
    A=np.asarray(A,dtype=float); A=(A+A.T)/2
    values,vectors=np.linalg.eigh(A)
    if np.allclose(A,0): return values,np.zeros(len(A))
    v=np.abs(vectors[:,-1]); return values,v/v.sum()

def expected_threat(P, reward):
    P=np.asarray(P,dtype=float); reward=np.asarray(reward,dtype=float)
    if np.any(P<0) or np.any(P.sum(axis=1)>1+1e-10): raise ValueError('Invalid transition matrix')
    if max(abs(np.linalg.eigvals(P)))>=1-1e-10: raise ValueError('Non-transient chain')
    return np.linalg.solve(np.eye(len(P))-P,reward)

def bootstrap_mean(x,seed=42,n=2000):
    x=np.asarray(x,dtype=float)
    if not len(x): raise ValueError('Empty sample')
    rng=np.random.default_rng(seed)
    return np.quantile(rng.choice(x,(n,len(x)),replace=True).mean(axis=1),[.025,.975])
