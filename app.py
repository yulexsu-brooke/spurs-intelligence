import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from itertools import combinations
from src.models import *
from src.data import demo,validate
st.set_page_config(page_title='Spurs Intelligence',layout='wide')
st.title('SPURS INTELLIGENCE')
st.caption('Unofficial research prototype | Mathematical football analytics')
f=st.sidebar.file_uploader('Upload player-match CSV',type='csv')
try: df=validate(pd.read_csv(f) if f else demo())
except Exception as e: st.error(str(e)); st.stop()
if f is None: st.warning('Synthetic demonstration data. No real player ratings or club affiliation.')
else: st.info('User-supplied data; provenance and metric definitions must be verified by the user.')
agg=df.groupby('player')[FEATURES].mean(); X=percentiles(agg)
if len(X)<2: st.error('At least two players required'); st.stop()
player=st.sidebar.selectbox('Reference player',X.index)
w=[st.sidebar.slider(c,0,100,v) for c,v in zip(FEATURES,[35,25,30,10])]
if not sum(w): st.error('Set at least one positive weight'); st.stop()
a,b,c,d=st.tabs(['Recruitment','PCA & uncertainty','Pair optimization','Mathematical laboratory'])
with a:
    ranking=X.assign(fit=fit_scores(X,w),similarity=cosine(X,X.loc[player])).sort_values('fit',ascending=False)
    st.dataframe(ranking)
    fig=go.Figure()
    for name in [player,ranking.index[0]]:
        fig.add_trace(go.Scatterpolar(r=X.loc[name].tolist()+[X.loc[name].iloc[0]],theta=FEATURES+[FEATURES[0]],fill='toself',name=name))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0,100])))
    st.plotly_chart(fig,use_container_width=True)
with b:
    Z=StandardScaler().fit_transform(agg); pca=PCA(n_components=2); coords=pca.fit_transform(Z)
    st.plotly_chart(px.scatter(x=coords[:,0],y=coords[:,1],text=agg.index,labels={'x':'PC1','y':'PC2'}),use_container_width=True)
    st.write('Explained variance ratios',pca.explained_variance_ratio_)
    st.dataframe(pd.DataFrame(pca.components_.T,index=FEATURES,columns=['PC1','PC2']))
    metric=st.selectbox('Metric',FEATURES); sample=df.loc[df.player==player,metric]
    st.write('Match-level mean and 95% bootstrap interval',float(sample.mean()),bootstrap_mean(sample).tolist())
    st.caption('IID match bootstrap; small samples and dependence limit inference.')
with c:
    pairs=[]
    for i,j in combinations(X.index,2):
        # Coverage objective: best percentile in each dimension, not predicted match performance.
        score=fit_scores(np.maximum(X.loc[i],X.loc[j]),w)
        pairs.append((i,j,float(score)))
    st.dataframe(pd.DataFrame(pairs,columns=['Player 1','Player 2','Coverage objective']).sort_values('Coverage objective',ascending=False))
    st.caption('Exhaustive two-player optimization; ignores chemistry, budget and positional constraints.')
with d:
    st.subheader('Markov expected threat — illustrative 3-zone model')
    P=np.array([[.2,.5,.1],[.1,.2,.4],[0,.1,.2]]); r=np.array([.01,.04,.18]); V=expected_threat(P,r)
    st.latex(r'V=(I-P)^{-1}r'); st.dataframe(pd.DataFrame({'zone':[1,2,3],'xT':V}))
    st.subheader('Spectral pass network — illustrative adjacency')
    A=np.array([[0,8,2,1],[4,0,5,3],[2,5,0,7],[1,2,3,0]])
    eig,central=spectral_centrality(A); st.dataframe(pd.DataFrame({'node':list('ABCD'),'centrality':central})); st.write('Eigenvalues',eig)
    st.caption('Both examples use invented matrices, not observed match events.')
