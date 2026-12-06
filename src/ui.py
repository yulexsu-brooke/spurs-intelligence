import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from .tactics import *
from .gallery import photo,PHOTOS
import base64,html
from .design import section, cards, NAVY, data_uri
def gallery(df, former=None):
    section('02 / Squad','First team')
    st.caption('Current squad: FPL feed with explicit roster corrections. Supplied portraits may belong to a different season.')
    if df is None:
        st.info('Live roster unavailable. Showing supplied image archive without asserting current membership.')
        items=[(p,slug) for slug,p in sorted(PHOTOS.items())]
        for k in range(0,len(items),4):
            for col,(p,slug) in zip(st.columns(4),items[k:k+4]):
                with col: st.image(str(p),use_container_width=True); st.caption(slug)
        return
    left,right=st.columns([2,1])
    with left: q=st.text_input('Search squad',placeholder='Search player name…')
    with right: pos=st.selectbox('Position filter',['All',*sorted(df.Position.dropna().unique())])
    d=df[df.Player.str.contains(q,case=False,regex=False)]
    if pos!='All': d=d[d.Position==pos]
    st.caption(f'{len(d)} player records · season data · *FPL assists')
    with st.expander('Portrait library / photo coverage'):
        st.caption(f'{len(PHOTOS)} local portrait files detected. Public GitHub downloads exclude these files by design. Copy authorized images into assets/players and restart the app.')
        coverage = d.apply(lambda p: photo(p.Player,p.get('web_name',''),p.Club),axis=1) if not d.empty else pd.Series(dtype=object)
        st.write(f'{int(coverage.notna().sum())} / {len(d)} displayed players matched')
        st.dataframe(pd.DataFrame({'Player':d.Player,'FPL display name':d.get('web_name',''),'Portrait':coverage.map(lambda p: p.name if p else 'Not matched')}),hide_index=True)

    order=['Goalkeeper','Defender','Midfielder','Forward']
    for group in order+[x for x in d.Position.dropna().unique() if x not in order]:
        subset=d[d.Position==group].sort_values('minutes',ascending=False)
        if not subset.empty:
            section('Position group',group+'s');cards(subset)
    if d.empty: st.info('No players match your filters.')

    st.divider()
    st.subheader('Former / unregistered players')
    st.caption('Separate from current squad and excluded from XI optimization. Unavailable FPL registrations do not by themselves prove a transfer. Romero exclusion is a user-provided roster correction.')
    if former is not None and not former.empty:
        fields=['Player','Club','Position','minutes','Roster note']
        st.dataframe(former[fields],hide_index=True)
    else:
        st.info('No former or unregistered records found in this feed.')

def tactical(squad,league):
    section('06 / Tactical laboratory','Build your optimal XI');st.caption('Exploratory season-level proxies, not observed performance at exact positions. Set eligible roles manually. No injury forecast.')
    mins=st.slider('Minimum season minutes for scoring',90,1800,270,90,key='tmins')
    default={'Goalkeeper':['GK'],'Defender':[],'Midfielder':[],'Forward':['ST']}
    eligible={}
    with st.expander('1 · Confirm eligible roles for each player',expanded=True):
        for _,p in squad.iterrows():
            eligible[p.id]=st.multiselect(p.Player,list(WEIGHTS),default=default.get(p.Position,[]),key=f'role{p.id}')
    scores=score_matrix(squad,league,eligible,mins); names=squad.set_index('id').Player
    st.subheader('2 · Role compatibility matrix');st.dataframe(scores.rename(index=names).style.format('{:.1f}',na_rep='—').background_gradient(cmap='Blues',vmin=0,vmax=100))
    st.caption('Midrank percentiles against league FPL positional cohorts. Missing required metrics remain unscored. LB/RB and LW/RW use identical proxies; they cannot distinguish flank suitability. Scores are not calibrated ratings.')
    with st.expander('Model weights and definitions'): st.dataframe(pd.DataFrame(WEIGHTS).fillna(0));st.write('All inputs per 90; FPL assists differ from conventional assists. No passing, pressing or positional tracking. Wing-backs use full-back proxies.')
    results={f:optimize(scores,f) for f in FORMATIONS}; valid={f:r for f,r in results.items() if r is not None}
    st.subheader('3 · Compare feasible formations')
    if not valid: st.info('No feasible XI yet. Confirm enough eligible players and check data coverage; the optimizer will not fill missing slots with invented ratings.');return
    summary=pd.DataFrame([{'Formation':f,'Mean role score':r.score.mean()} for f,r in valid.items()]).sort_values('Mean role score',ascending=False);st.dataframe(summary,hide_index=True);st.plotly_chart(px.bar(summary,x='Formation',y='Mean role score',color_discrete_sequence=[NAVY],text_auto='.1f'),use_container_width=True,theme=None)
    st.caption('Highest modeled utility, not predicted win probability; role mixes differ across formations and scores are not validated across them.')
    f=st.selectbox('Formation',list(valid),index=list(valid).index(summary.iloc[0].Formation));r=valid[f]; byid=squad.set_index('id');fig=go.Figure();fig.add_shape(type='rect',x0=0,x1=100,y0=0,y1=100,line_color='white');fig.add_shape(type='line',x0=0,x1=100,y0=50,y1=50,line_color='white');fig.add_shape(type='circle',x0=40,x1=60,y0=43.5,y1=56.5,line_color='#adbedf')
    for i in range(10): fig.add_shape(type='rect',x0=0,x1=100,y0=i*10,y1=(i+1)*10,line_width=0,fillcolor=('#203469' if i%2 else '#172b60'),layer='below')
    for y0,y1 in [(0,16),(84,100)]: fig.add_shape(type='rect',x0=23,x1=77,y0=y0,y1=y1,line_color='#adbedf')
    for y0,y1 in [(0,6),(94,100)]: fig.add_shape(type='rect',x0=37,x1=63,y0=y0,y1=y1,line_color='#adbedf')
    fig.add_trace(go.Scatter(x=[50],y=[50],mode='markers',marker=dict(size=4,color='white'),showlegend=False,hoverinfo='skip'))
    offset=0
    for level,count in enumerate(ROWS[f]):
        for j in range(count):
            row=r.iloc[offset+j];p=byid.loc[row.id]; x=(j+1)*100/(count+1);y=10+80*level/(len(ROWS[f])-1);img=photo(p.Player,p.get('web_name',''),p.Club)
            if img:
                fig.add_layout_image(dict(source=data_uri(img),x=x,y=y+5,xref='x',yref='y',sizex=13,sizey=14,xanchor='center',yanchor='bottom',layer='above'))
            fig.add_trace(go.Scatter(x=[x],y=[y],mode='markers+text',marker=dict(size=12,color='white',line=dict(color='#e53246',width=2)),text=[f'{html.escape(p.Player)}<br>{row.role} · {row.score:.1f}'],textposition='bottom center',textfont=dict(color='white',size=11,family='Arial'),showlegend=False,hoverinfo='text'))
        offset+=count
    fig.update_layout(height=720,plot_bgcolor=NAVY,paper_bgcolor=NAVY,margin=dict(l=20,r=20,t=20,b=20),xaxis=dict(range=[-4,104],visible=False),yaxis=dict(range=[-5,110],visible=False));st.plotly_chart(fig,use_container_width=True,theme=None)
    st.dataframe(r.assign(Player=r.id.map(names))[['Player','role','score']],hide_index=True)

def historical():
    section('07 / Match intelligence','Historical formations');st.caption('StatsBomb Open Data · Premier League 2015/16 · only covered Tottenham matches. Starting XI formation, not in-game changes. Historical cohort is separate from current FPL data.')
    if st.button('Load historical match index'):
        try: st.session_state.sb_matches=historical_matches()
        except Exception as e: st.error(str(e))
    matches=st.session_state.get('sb_matches',[])
    if not matches:return
    n=st.slider('Maximum matches to retrieve',1,len(matches),min(10,len(matches))) if len(matches)>1 else 1
    if st.button('Analyze recorded formations'):
        rows=[];lineups=[];errors=[];progress=st.progress(0.)
        for i,m in enumerate(sorted(matches,key=lambda m:m['match_date'],reverse=True)[:n]):
            try:
                row,xi=historical_row(m,sb(f"events/{m['match_id']}.json"))
                if row:rows.append(row);lineups.extend(xi)
                else:errors.append(str(m['match_id'])+' missing formation')
            except Exception as e:errors.append(str(m['match_id'])+': '+str(e))
            progress.progress((i+1)/n)
        st.session_state.sb_result=(rows,lineups,errors)
    if 'sb_result' not in st.session_state:return
    rows,lineups,errors=st.session_state.sb_result
    if errors:st.warning(f'{len(errors)} matches unavailable: '+ '; '.join(errors))
    if not rows:return
    d=pd.DataFrame(rows);summary=d.groupby('formation').agg(matches=('points','size'),points_per_game=('points','mean'),win_rate=('win','mean'),goals_for=('GF','mean'),goals_against=('GA','mean')).reset_index();st.dataframe(summary,hide_index=True);st.plotly_chart(px.bar(summary,x='formation',y='points_per_game',text='matches',color_discrete_sequence=[NAVY]),use_container_width=True,theme=None);st.dataframe(d,hide_index=True);st.dataframe(pd.DataFrame(lineups).groupby(['player','position','formation']).size().rename('starts').reset_index(),hide_index=True);st.caption('Descriptive associations only; opponent strength, selection bias and small sample sizes confound comparisons. Data: StatsBomb Open Data.');st.download_button('Export match summary',d.to_csv(index=False),'historical_formations.csv')
