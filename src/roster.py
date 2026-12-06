"""Keep roster corrections separate from observed match statistics."""
import pandas as pd
from .tactics import key
from .gallery import portrait_key

# User-supplied correction; not independently verified transfer reporting.
EXCLUDED={'cristianromero','romero','cutiromero'}

def split_roster(df):
    spurs=df.Club.str.contains('Spurs|Tottenham',case=False,na=False)
    names=df.Player.map(key)
    short=df.get('web_name',pd.Series('',index=df.index)).map(key)
    manual=names.isin(EXCLUDED)|((short=='romero')&spurs)
    # FPL 'u' denotes unavailable; keep it separate without claiming departure.
    unavailable=df.get('status',pd.Series('',index=df.index)).eq('u')
    archived=df.apply(lambda p: portrait_key(p.Player,p.get('web_name',''),p.Club) is not None,axis=1)
    current=df[spurs & ~manual & ~unavailable].copy()
    former=df[manual | (spurs & unavailable) | (~spurs & archived)].copy()
    former['Roster note']='Supplied portrait; not listed at Spurs in FPL'
    former.loc[spurs & unavailable,'Roster note']='FPL unavailable / registration needs checking'
    former.loc[manual,'Roster note']='Excluded by user roster correction'
    if not manual.any():
        former=pd.concat([former,pd.DataFrame([{'Player':'Cristian Romero','Club':'Not verified','Position':'Defender','minutes':float('nan'),'Roster note':'Excluded by user roster correction; no matching feed record'}])],ignore_index=True)
    return current,former
