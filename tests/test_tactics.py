import pandas as pd
import numpy as np
from src.tactics import optimize,WEIGHTS,historical_row

def test_assignment():
    s=pd.DataFrame(70.,index=range(12),columns=list(WEIGHTS));r=optimize(s,'4-3-3');assert len(r)==11 and r.id.nunique()==11

def test_missing():
    s=pd.DataFrame(np.nan,index=range(12),columns=list(WEIGHTS));assert optimize(s,'4-3-3') is None

def test_historical():
    m={'match_id':1,'match_date':'2016-01-01','home_team':{'home_team_name':'Tottenham Hotspur','home_team_id':1},'away_team':{'away_team_name':'Other','away_team_id':2},'home_score':2,'away_score':0};e=[{'type':{'name':'Starting XI'},'team':{'id':1},'tactics':{'formation':4231,'lineup':[]}}];row,_=historical_row(m,e);assert row['formation']=='4-2-3-1' and row['points']==3
