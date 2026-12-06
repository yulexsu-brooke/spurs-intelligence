import pandas as pd
import requests
import numpy as np
BASE='https://fantasy.premierleague.com/api/'
METRICS=['goals_scored','assists','expected_goals','expected_assists','tackles','recoveries','interceptions','saves','clean_sheets']
def fetch(path):
    r=requests.get(BASE+path,timeout=25,headers={'User-Agent':'SpursIntelligence research prototype'})
    r.raise_for_status()
    return r.json()
def players(payload):
    d=pd.DataFrame(payload['elements'])
    d['Player']=d.first_name+' '+d.second_name
    d['Club']=d.team.map({t['id']:t['name'] for t in payload['teams']})
    d['Position']=d.element_type.map({t['id']:t['singular_name'] for t in payload['element_types']})
    for c in ['minutes',*METRICS]:
        if c in d: d[c]=pd.to_numeric(d[c],errors='coerce')
    for c in METRICS:
        if c in d: d[c+'_90']=90*d[c]/d.minutes.replace(0,np.nan)
    return d
