import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
import requests
import unicodedata

FORMATIONS={
'4-2-3-1':['GK','LB','CB','CB','RB','DM','DM','LW','AM','RW','ST'],
'4-3-3':['GK','LB','CB','CB','RB','DM','CM','CM','LW','ST','RW'],
'3-5-2':['GK','CB','CB','CB','LB','CM','DM','CM','RB','ST','ST'],
'3-4-3':['GK','CB','CB','CB','LB','CM','CM','RB','LW','ST','RW']}
ROWS={'4-2-3-1':[1,4,2,3,1],'4-3-3':[1,4,3,3],'3-5-2':[1,3,5,2],'3-4-3':[1,3,4,3]}
# Broad FPL positions do not establish detailed roles; manual eligibility is mandatory.
WEIGHTS={'GK':{'saves':.6,'clean_sheets':.4},'CB':{'tackles':.3,'recoveries':.4,'interceptions':.3},'LB':{'tackles':.3,'recoveries':.25,'expected_assists':.45},'RB':{'tackles':.3,'recoveries':.25,'expected_assists':.45},'DM':{'tackles':.35,'recoveries':.4,'interceptions':.25},'CM':{'recoveries':.35,'expected_assists':.45,'expected_goals':.2},'AM':{'expected_assists':.6,'expected_goals':.4},'LW':{'expected_assists':.45,'expected_goals':.55},'RW':{'expected_assists':.45,'expected_goals':.55},'ST':{'expected_goals':.75,'expected_assists':.25}}
GROUP={'GK':'Goalkeeper','CB':'Defender','LB':'Defender','RB':'Defender','DM':'Midfielder','CM':'Midfielder','AM':'Midfielder','LW':'Midfielder','RW':'Midfielder','ST':'Forward'}
def key(s): return ''.join(c for c in unicodedata.normalize('NFKD',str(s).lower()) if c.isascii() and c.isalnum())
def score_matrix(squad,league,eligibility,min_minutes=270):
    out=pd.DataFrame(np.nan,index=squad.id,columns=list(WEIGHTS))
    for role,weights in WEIGHTS.items():
        cols=[m+'_90' for m in weights]
        if not set(cols)<=set(league): continue
        cohort=league[(league.Position==GROUP[role])&(league.minutes>=min_minutes)].dropna(subset=cols)
        if len(cohort)<5: continue
        for _,p in squad.iterrows():
            if role not in eligibility.get(p.id,[]) or p.minutes<min_minutes or p[cols].isna().any(): continue
            # Compare to common positional reference distributions, even for explicitly allowed cross-position players.
            out.loc[p.id,role]=sum(w*100*((cohort[m+'_90']<p[m+'_90']).sum()+.5*(cohort[m+'_90']==p[m+'_90']).sum())/len(cohort) for m,w in weights.items())
    return out

def optimize(scores,formation):
    roles=FORMATIONS[formation]; a=scores[roles].to_numpy(dtype=float)
    if len(a)<11: return None
    cost=np.where(np.isfinite(a),-a,1e9); i,j=linear_sum_assignment(cost)
    if len(j)!=11 or not np.isfinite(a[i,j]).all(): return None
    return pd.DataFrame({'id':scores.index.to_numpy()[i],'slot':j,'role':[roles[k] for k in j],'score':a[i,j]}).sort_values('slot')

BASE='https://raw.githubusercontent.com/statsbomb/open-data/master/data/'
def sb(path):
    r=requests.get(BASE+path,timeout=25);r.raise_for_status();return r.json()
def historical_matches():
    return [m for m in sb('matches/2/27.json') if any('tottenham' in m[k][k+'_name'].lower() for k in ['home_team','away_team'])]
def historical_row(m,events):
    home='tottenham' in m['home_team']['home_team_name'].lower(); team=m['home_team' if home else 'away_team']; tid=team['home_team_id' if home else 'away_team_id']; gf=m['home_score' if home else 'away_score']; ga=m['away_score' if home else 'home_score']
    start=next((e for e in events if e.get('type',{}).get('name')=='Starting XI' and e.get('team',{}).get('id')==tid),None)
    if not start or not start.get('tactics',{}).get('formation'): return None,[]
    formation='-'.join(str(start['tactics']['formation'])); row={'match_id':m['match_id'],'date':m['match_date'],'opponent':m['away_team']['away_team_name'] if home else m['home_team']['home_team_name'],'formation':formation,'GF':gf,'GA':ga,'points':3 if gf>ga else 1 if gf==ga else 0,'win':int(gf>ga)}
    lineup=[{'match_id':m['match_id'],'player':p['player']['name'],'position':p['position']['name'],'formation':formation} for p in start['tactics']['lineup']]
    return row,lineup
