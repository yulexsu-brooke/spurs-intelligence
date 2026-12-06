import pandas as pd
import numpy as np
from .models import FEATURES

def demo():
    rng=np.random.default_rng(42)
    names=['Demo A','Demo B','Demo C','Demo D','Demo E','Demo F']
    rows=[]
    for i,name in enumerate(names):
        for match in range(12):
            rows.append([name,match,*np.clip(rng.normal([6+i*.4,85-i,5+i*.3,2+i*.2],[1,4,1,.5]),0,None)])
    return pd.DataFrame(rows,columns=['player','match',*FEATURES])

def validate(df):
    required=['player','match',*FEATURES]
    if not set(required)<=set(df): raise ValueError('Required columns: '+', '.join(required))
    df=df[required].copy()
    if df.isna().any().any() or df.duplicated(['player','match']).any(): raise ValueError('Missing or duplicate rows')
    for c in FEATURES: df[c]=pd.to_numeric(df[c],errors='raise')
    if not np.isfinite(df[FEATURES]).all().all() or (df[FEATURES]<0).any().any(): raise ValueError('Invalid numeric data')
    return df
