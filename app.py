import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from src.fpl import fetch,players,METRICS
from src.models import expected_threat,spectral_centrality,bootstrap_mean
from datetime import datetime,timezone
from src.ui import gallery,tactical,historical
from src.gallery import photo
from src.roster import split_roster
st.set_page_config(page_title='Spurs Intelligence',layout='wide')
from src.design import configure,hero,overview,section,NAVY
configure()
hero()
@st.cache_data(ttl=1800)
def load():
    return players(fetch('bootstrap-static/')),datetime.now(timezone.utc).isoformat(timespec='seconds')
@st.cache_data(ttl=1800)
def history(pid): return pd.DataFrame(fetch(f'element-summary/{pid}/')['history'])
if st.sidebar.button('Refresh data'): st.cache_data.clear()
st.sidebar.caption('Source: Fantasy Premier League public-facing API. No affiliation with Tottenham Hotspur FC.')
home,g,a,b,c,t,formation_tab,d=st.tabs(['Overview','First team','Player comparison','Recruitment & PCA','Player match history','Optimal XI','Historical formations','Mathematics lab'])
try:
    df,stamp=load(); error=None
except Exception as e:
    df=None; error=str(e)
if df is None:
    st.error('Live data unavailable. No fabricated player values substituted. '+error)
else:
    current, former = split_roster(df)
    st.caption('FPL current-season snapshot • Retrieved '+stamp+' • FPL assists use fantasy rules.')
    with a:
        section("03 / Scouting", "Player comparison")
        clubs=sorted(df.Club.dropna().unique()); default=next((x for x in clubs if 'spurs' in x.lower() or 'tottenham' in x.lower()),clubs[0])
        club=st.selectbox('Club',clubs,index=clubs.index(default)); squad=current if club==default else df[df.Club==club]
        fields=['Player','Position','minutes']+[m for m in METRICS if m in df]
        st.dataframe(squad[fields].sort_values('minutes',ascending=False),hide_index=True)
        opts=df.set_index('id'); ids=opts.index.tolist(); tonali=next((i for i in ids if 'tonali' in opts.loc[i,'Player'].lower()),ids[0]); other=next((i for i in squad.id if i!=tonali),ids[-1])
        chosen=st.multiselect('Compare players',ids,default=[tonali,other],format_func=lambda i: opts.loc[i,'Player']+' · '+opts.loc[i,'Club'])
        if chosen:
            sub=opts.loc[chosen]; metrics=[m+'_90' for m in METRICS if m+'_90' in df and sub[m+'_90'].notna().all()]
            if metrics: st.plotly_chart(px.bar(sub.reset_index().melt(id_vars='Player',value_vars=metrics),x='variable',y='value',color='Player',barmode='group',color_discrete_sequence=[NAVY,'#7896bd','#b59a60']),use_container_width=True,theme=None)
            st.dataframe(sub[fields],hide_index=True)
    with b:
        section("04 / Recruitment", "Player style & similarity")
        pos=sorted(df.Position.dropna().unique()); position=st.selectbox('Comparison position',pos,index=next((i for i,p in enumerate(pos) if 'midfield' in p.lower()),0)); mins=st.slider('Minimum season minutes',90,1800,450,90)
        cohort=df[(df.Position==position)&(df.minutes>=mins)].copy()
        available=[m+'_90' for m in METRICS if m+'_90' in cohort and cohort[m+'_90'].notna().all() and cohort[m+'_90'].nunique()>1]
        selected=st.multiselect('Model features (per 90 minutes)',available,default=available)
        if len(cohort)<2 or len(selected)<2: st.info('Choose at least two varying features and two eligible players.')
        else:
            X=cohort[selected]; ranks=X.rank(pct=True)*100
            w=np.array([st.slider('Weight: '+m,0,10,5,key=m) for m in selected]);
            if w.sum():
                cohort['Utility score']=ranks.to_numpy()@(w/w.sum()); st.dataframe(cohort[['Player','Club','minutes','Utility score']].sort_values('Utility score',ascending=False),hide_index=True)
            st.caption('Subjective weighted percentiles, not validated tactical fit. FPL data lacks passing coordinates and pressure events.')
            Z=StandardScaler().fit_transform(X); pca=PCA(n_components=2); xy=pca.fit_transform(Z); cohort['PC1']=xy[:,0]; cohort['PC2']=xy[:,1]
            st.plotly_chart(px.scatter(cohort,x='PC1',y='PC2',hover_name='Player',color='Club'),use_container_width=True,theme=None)
            st.write('Explained variance',pca.explained_variance_ratio_); st.dataframe(pd.DataFrame(pca.components_.T,index=selected,columns=['PC1','PC2']))
            ref=st.selectbox('Similarity reference',cohort.index,format_func=lambda i:cohort.loc[i,'Player'],index=next((j for j,i in enumerate(cohort.index) if 'tonali' in cohort.loc[i,'Player'].lower()),0)); v=Z[cohort.index.get_loc(ref)]; dist=np.linalg.norm(Z-v,axis=1); cohort['Standardized Euclidean distance']=dist
            st.dataframe(cohort[['Player','Club','Standardized Euclidean distance']].sort_values('Standardized Euclidean distance').head(12),hide_index=True)
    with c:
        section("05 / Performance", "Match-by-match form")
        opts=df.set_index('id'); ids=opts.index.tolist(); pid=st.selectbox('Player history',ids,index=next((j for j,i in enumerate(ids) if 'tonali' in opts.loc[i,'Player'].lower()),0),format_func=lambda i:opts.loc[i,'Player'])
        try:
            h=history(int(pid))
            if h.empty: st.info('No match history available.')
            else:
                ms=[m for m in ['minutes','goals_scored','assists','expected_goals','expected_assists','total_points'] if m in h]; metric=st.selectbox('Match statistic',ms); h[metric]=pd.to_numeric(h[metric],errors='coerce'); h=h.sort_values('kickoff_time'); st.plotly_chart(px.line(h,x='kickoff_time',y=metric,markers=True,color_discrete_sequence=[NAVY]),use_container_width=True,theme=None); st.dataframe(h[['round',*ms]],hide_index=True)
                played=h.loc[h.minutes>0,metric].dropna();
                if len(played)>=2: st.write('Mean per appearance',float(played.mean()),'95% IID bootstrap interval',bootstrap_mean(played).tolist()); st.caption('Exploratory interval; matches may be dependent.')
        except Exception as e: st.warning('History unavailable: '+str(e))
with home:
    overview(None if df is None else current, None if df is None else former, None if df is None else stamp)
with g:
    gallery(None if df is None else current, None if df is None else former)
with t:
    if df is not None:
        squad=current
        if not squad.empty: tactical(squad,df)
        else: st.info("Tottenham not found in current feed.")
    else: st.info("Live data required for current XI optimization.")
with formation_tab:
    historical()
with d:
    section("08 / Research", "Mathematics laboratory")
    st.warning('Illustrative mathematics only: matrices below are synthetic, not FPL observations.')
    P=np.array([[.2,.5,.1],[.1,.2,.4],[0,.1,.2]]); r=np.array([.01,.04,.18]); V=expected_threat(P,r)
    st.latex(r'V=(I-P)^{-1}r'); st.dataframe(pd.DataFrame({'zone':[1,2,3],'xT':V}))
    v=np.zeros(3); residual=[]
    for i in range(25):
        v=r+P@v; residual.append(np.linalg.norm(v-r-P@v))
    st.plotly_chart(px.line(y=residual,log_y=True,labels={'x':'Iteration','y':'Residual norm'},color_discrete_sequence=[NAVY]),use_container_width=True,theme=None)
    A=np.array([[0,8,2,1],[4,0,5,3],[2,5,0,7],[1,2,3,0]]); eig,central=spectral_centrality(A); st.write('Passing graph eigenvalues (synthetic)',eig); st.dataframe(pd.DataFrame({'node':list('ABCD'),'centrality':central}))
