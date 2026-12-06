import pandas as pd
from src.roster import split_roster

def test_departed_and_unavailable_excluded():
    d=pd.DataFrame({'Player':['Cristian Romero','Active Player','Unavailable Player'],'Club':['Spurs']*3,'Position':['Defender']*3,'minutes':[900,400,0],'status':['a','a','u'],'web_name':['Romero','Active','Unavailable']})
    current,former=split_roster(d)
    assert current.Player.tolist()==['Active Player']
    assert set(former.Player)=={'Cristian Romero','Unavailable Player'}
