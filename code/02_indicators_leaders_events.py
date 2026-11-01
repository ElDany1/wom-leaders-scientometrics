"""Descriptive indicators, historical leader classification and first-collaboration events.
Input: BibFusion tables (All_*.csv) in $BIBFUSION_DIR and data/screening_registry.csv."""
import re, json, itertools, numpy as np, pandas as pd
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=os.environ.get('BIBFUSION_DIR',os.path.join(ROOT,'data','bibfusion'))
O=os.path.join(ROOT,'outputs')+'/'
FG=os.path.join(ROOT,'figures')+'/'
os.makedirs(O,exist_ok=True); os.makedirs(FG,exist_ok=True)
A=pd.read_csv(f'{B}/All_Articles.csv',low_memory=False); AA=pd.read_csv(f'{B}/All_ArticleAuthor.csv',low_memory=False)
AU=pd.read_csv(f'{B}/All_Authors.csv',low_memory=False); AF=pd.read_csv(f'{B}/All_Affiliation.csv',low_memory=False)
CI=pd.read_csv(f'{B}/All_Citation.csv',low_memory=False); SJ=pd.read_csv(f'{B}/All_Scimagodb.csv',low_memory=False)
cr=pd.read_csv(os.path.join(ROOT,'data','screening_registry.csv'))
inc=set(cr.SR[cr.included==1])
D=A[A.SR.isin(inc)&(A.ismainarticle.astype(str).str.lower()=='true')].copy()
D['year']=pd.to_numeric(D.year).astype(int); D['cited_by']=pd.to_numeric(D.cited_by).fillna(0)
D['base']=[('Ambas' if w and s else 'Solo WoS' if w else 'Solo Scopus') for w,s in zip(D.ismain_wos.astype(str).str.lower()=='true',D.ismain_scopus.astype(str).str.lower()=='true')]
assert len(D)==101, len(D)
EXT=2026  # año de extracción (citas acumuladas a oct-2026)
D['age']=EXT-D.year; D['cpy']=D.cited_by/D.age
R={}
# ---------- autores (PersonID de BibFusion sin corregir; se eliminan solo filas idénticas doc-persona)
X=AA[AA.SR.isin(inc)].copy(); X['PersonID']=X.PersonID.fillna(X.AuthorID).astype(str)
X=X[X.PersonID!='NAME:|']
X=X.sort_values('AuthorOrder').drop_duplicates(['SR','PersonID'])
X=X.merge(D[['SR','year','cited_by','cpy']],on='SR')
nm=AU.dropna(subset=['PersonID']).drop_duplicates('PersonID').set_index('PersonID').AuthorFullName
team=AA[AA.SR.isin(inc)].groupby('SR').AuthorOrder.max()  # tamaño de equipo = posiciones de autor
D['team']=D.SR.map(team).fillna(1).astype(int)
X['first']=X.AuthorOrder==1; X['solo']=X.SR.map(team)==1
# ---------- 1. producción anual
yrs=list(range(2015,2026))
py=D.groupby('year').agg(docs=('SR','size'),citas=('cited_by','sum')).reindex(yrs,fill_value=0)
pb=pd.crosstab(D.year,D.base).reindex(yrs,fill_value=0)
first_year=X.groupby('PersonID').year.min()
act=X.groupby('year').PersonID.nunique().reindex(yrs,fill_value=0)
new=first_year.value_counts().reindex(yrs,fill_value=0)
py=py.join(pb).assign(autores_activos=act,autores_nuevos=new)
py['pct_nuevos']=(100*py.autores_nuevos/py.autores_activos).round(1)
py.to_csv(O+'t_anual.csv')
def cagr(a,b,n): return ((b/a)**(1/n)-1)*100
R['docs']=len(D); R['citas_total']=int(D.cited_by.sum()); R['citas_media']=round(D.cited_by.mean(),1); R['citas_mediana']=float(D.cited_by.median())
R['h_index']=int(sum(c>=i+1 for i,c in enumerate(sorted(D.cited_by,reverse=True))))
R['sin_citas']=int((D.cited_by==0).sum())
R['tcac_2015_2025']=round(cagr(py.docs.loc[2015:2017].mean(),py.docs.loc[2023:2025].mean(),8),1)  # trienios extremos centrados en 2016 y 2024
R['docs_2015_2019']=int(py.docs.loc[2015:2019].sum()); R['docs_2020_2025']=int(py.docs.loc[2020:2025].sum())
R['base']=D.base.value_counts().to_dict()
R['doctype']=D.document_type.value_counts().to_dict()
# ---------- 2. equipos y posiciones
R['team_media']=round(D.team.mean(),2); R['team_mediana']=float(D.team.median())
R['team_dist']={str(k):int(v) for k,v in D.team.clip(upper=6).value_counts().sort_index().items()}
R['pct_coautoria']=round(100*(D.team>1).mean(),1)
# países
F=AF[AF.SR.isin(inc)&(AF.Country!='NO COUNTRY')].copy()
F['Country']=F.Country.str.upper().replace({'UNITED STATES OF AMERICA':'UNITED STATES','TAIWAN (PROVINCE OF CHINA)':'TAIWAN','KOREA (REPUBLIC OF)':'SOUTH KOREA','VIET NAM':'VIETNAM','UNITED KINGDOM OF GREAT BRITAIN AND NORTHERN IRELAND':'UNITED KINGDOM'})
# usar también campo country del artículo como respaldo
dc={}
for sr,g in F.groupby('SR'): dc[sr]=set(g.Country)
for _,r in D.iterrows():
    if r.SR not in dc and isinstance(r.country,str): dc[r.SR]={c.strip().upper() for c in r.country.split(';') if c.strip()}
D['n_pais']=D.SR.map(lambda s:len(dc.get(s,set())))
R['docs_con_pais']=int((D.n_pais>0).sum()); R['pct_internacional']=round(100*(D.n_pais>1).sum()/max(1,(D.n_pais>0).sum()),1)
cp=pd.Series([c for s in dc.values() for c in s]).value_counts()
cit_p={c:sum(D.set_index('SR').cited_by[s] for s,cs in dc.items() if c in cs) for c in cp.index}
TP=pd.DataFrame({'documentos':cp,'citas':pd.Series(cit_p)}).sort_values(['documentos','citas'],ascending=False)
TP.to_csv(O+'t_paises.csv'); R['n_paises']=len(TP)
# revistas
D['revista']=D.source_title.fillna(D.journal)
q=SJ[SJ.SR.isin(inc)].drop_duplicates('SR').set_index('SR')['SJR Best Quartile']
D['Q']=D.SR.map(q).fillna('Sin SJR')
TJ=D.groupby('revista').agg(documentos=('SR','size'),citas=('cited_by','sum'),cuartil=('Q',lambda s:s.mode().iat[0])).sort_values(['documentos','citas'],ascending=False)
TJ.to_csv(O+'t_revistas.csv'); R['n_revistas']=len(TJ); R['revistas_1doc']=int((TJ.documentos==1).sum())
R['cuartiles']=D.Q.value_counts().to_dict()
# palabras clave
kw=D.author_keywords.dropna().str.upper().str.split(';').explode().str.strip()
kw=kw[kw.str.len()>2].replace({'ELECTRONIC WORD OF MOUTH':'EWOM','ELECTRONIC WORD-OF-MOUTH':'EWOM','E-WOM':'EWOM','ELECTRONIC WORD OF MOUTH (EWOM)':'EWOM','WORD-OF-MOUTH':'WORD OF MOUTH','WOM':'WORD OF MOUTH','SMES':'SME','SMALL AND MEDIUM ENTERPRISES':'SME','SMALL AND MEDIUM-SIZED ENTERPRISES':'SME','SMALL AND MEDIUM ENTERPRISES (SMES)':'SME','ONLINE REVIEW':'ONLINE REVIEWS','ENTREPRENEUR':'ENTREPRENEURSHIP','STARTUPS':'STARTUP','START-UPS':'STARTUP'})
kw.value_counts().head(20).to_csv(O+'t_keywords.csv')
# ---------- 3. autores
P=X.groupby('PersonID').agg(docs=('SR','nunique'),primer=('first','sum'),citas=('cited_by','sum'),y0=('year','min'),y1=('year','max'))
P['nombre']=P.index.map(lambda i:nm.get(i,i.split(':',1)[1]))
P['tipo']=P.index.str.split(':').str[0]
R['autorias']=len(X); R['personas']=len(P); R['tipos_id']=P.tipo.value_counts().to_dict()
R['pct_id']=round(100*P.tipo.isin(['ORCID','OA','SCOPUS']).mean(),1)
lot=P.docs.value_counts().sort_index(); R['lotka']={str(k):int(v) for k,v in lot.items()}
R['pct_un_doc']=round(100*(P.docs==1).mean(),1)
R['transitorios']=int(((P.docs==1)).sum())
P.sort_values(['docs','citas'],ascending=False).head(15).to_csv(O+'t_autores_top.csv')
P.sort_values('citas',ascending=False).head(10).to_csv(O+'t_autores_citados.csv')
R['autor_pos']={'primer':int(X['first'].sum()),'unico':int(X.solo.sum())}
# Lotka: ajuste n
x=np.log(lot.index.values.astype(float)); y=np.log(lot.values.astype(float))
R['lotka_n']=round(-np.polyfit(x,y,1)[0],2) if len(lot)>1 else None
# ---------- 4. red de coautoría
import networkx as nx
G=nx.Graph()
for sr,g in X.groupby('SR'):
    ids=list(g.PersonID); G.add_nodes_from(ids)
    for a,b in itertools.combinations(ids,2):
        if G.has_edge(a,b): G[a][b]['w']+=1
        else: G.add_edge(a,b,w=1)
comps=sorted(nx.connected_components(G),key=len,reverse=True)
R['red']={'nodos':G.number_of_nodes(),'aristas':G.number_of_edges(),'densidad':round(nx.density(G),4),'componentes':len(comps),'mayor_componente':len(comps[0]),'pct_mayor':round(100*len(comps[0])/G.number_of_nodes(),1),'aislados':sum(1 for c in comps if len(c)==1),'grado_medio':round(2*G.number_of_edges()/G.number_of_nodes(),2),'lazos_repetidos':sum(1 for *_,w in G.edges(data='w') if w>1)}
# componentes que contienen autores con >=2 docs
multi=set(P.index[P.docs>=2])
R['red']['componentes_con_multi']=sum(1 for c in comps if c&multi)
nx.write_gexf(G,O+'red_coautoria.gexf')
pd.to_pickle((G,comps,P),O+'red.pkl')
# ---------- 5. clasificación histórica de líderes (solo información hasta t-1)
rows=[]
for t in range(2016,2026):
    H=X[X.year<=t-1]
    if H.empty: continue
    st=H.groupby('PersonID').agg(prod=('SR','nunique'),first=('first','sum'),y0=('year','min'),cit=('cpy','sum'))
    # grado en la red hasta t-1
    Gt=nx.Graph()
    for sr,g in H.groupby('SR'):
        ids=list(g.PersonID); Gt.add_nodes_from(ids); Gt.add_edges_from(itertools.combinations(ids,2))
    st['deg']=pd.Series(dict(Gt.degree()))
    p90c=st.cit.quantile(.9); p90d=st.deg.quantile(.9)
    st['d_prod']=st['prod']>=2; st['d_imp']=st.cit>=p90c; st['d_aut']=st['first']>=1
    st['d_red']=st.deg>=p90d; st['d_pers']=st.y0<=t-2
    st['d_eq']=st['first']>=2
    nd=st[['d_prod','d_imp','d_aut','d_red','d_pers']].sum(axis=1)
    st['flex']=(nd>=2)&st.d_prod
    st['mod']=(nd>=3)&st.d_prod&(st.d_aut)&st.d_pers
    st['res']=st.d_prod&st.d_imp&st.d_aut&st.d_pers&st.d_eq
    for _,(pid,r) in enumerate(st.iterrows()):
        rows.append(dict(t=t,PersonID=pid,flex=r.flex,mod=r['mod'],res=r.res,prod=r['prod']))
L=pd.DataFrame(rows)
LY=L.groupby('t')[['flex','mod','res']].sum().reindex(range(2016,2026),fill_value=0).astype(int)
LY.to_csv(O+'t_lideres_anual.csv')
R['lideres_unicos']={k:int(L[L[k]].PersonID.nunique()) for k in ['flex','mod','res']}
# ---------- 6. eventos de primera colaboración con un líder previo
ev=[]
for k in ['flex','mod','res']:
    lead={(r.t,r.PersonID) for r in L[L[k]].itertuples()}
    done=set()
    for sr,g in X.sort_values('year').groupby('SR',sort=False):
        pass
    order=D.sort_values('year')[['SR','year']]
    for sr,t in order.itertuples(index=False):
        ids=list(X[X.SR==sr].PersonID)
        Ls=[i for i in ids if (t,i) in lead]
        if not Ls: continue
        for i in ids:
            if i in Ls or (i,k) in done: continue
            done.add((i,k))
            prev=X[(X.PersonID==i)&(X.year<t)]; post=X[(X.PersonID==i)&(X.year>t)]
            post_wo=post[~post.SR.isin(set(X[X.PersonID.isin(Ls)].SR))]
            ev.append(dict(defin=k,PersonID=i,G=t,SR=sr,leaders=';'.join(Ls),pre_docs=prev.SR.nunique(),post_docs=post.SR.nunique(),post_sin_lider=post_wo.SR.nunique(),
                           pre_years=t-2015, post_years=2025-t, first_author=bool(X[(X.SR==sr)&(X.PersonID==i)]['first'].iloc[0])))
E=pd.DataFrame(ev); E.to_csv(O+'t_eventos.csv',index=False)
def evsum(k):
    e=E[E.defin==k] if len(E) else E
    if len(e)==0: return dict(eventos=0,cohortes=0,ventana_3_3=0,ventana_5_5=0,con_pre=0,con_post=0,post_sin_lider=0)
    return dict(eventos=len(e),cohortes=e.G.nunique(),anios=sorted(e.G.unique().tolist()),ventana_3_3=int(((e.pre_years>=3)&(e.post_years>=3)).sum()),ventana_5_5=int(((e.pre_years>=5)&(e.post_years>=5)).sum()),
                con_pre=int((e.pre_docs>0).sum()),con_post=int((e.post_docs>0).sum()),post_sin_lider=int((e.post_sin_lider>0).sum()),primer_autor=int(e.first_author.sum()))
R['eventos']={k:evsum(k) for k in ['flex','mod','res']}
# elegibles con actividad observable pre y post (al menos 1 doc antes y 1 después)
R['eventos_obs']={k:int(((E.defin==k)&(E.pre_docs>0)&(E.post_docs>0)).sum()) if len(E) else 0 for k in ['flex','mod','res']}
# ---------- 7. trayectorias descriptivas: autores con >=2 docs
M=P[P.docs>=2].copy()
def traj(pid):
    s=X[X.PersonID==pid].sort_values('year'); return ' → '.join(str(y) for y in s.year)
M['trayectoria']=M.index.map(traj)
M.to_csv(O+'t_multi.csv')
# ---------- 8. referencias más citadas (hombros intelectuales)
C=CI[CI.SR.isin(inc)].drop_duplicates()
R['refs_total']=len(C); R['refs_unicas']=C.SR_ref.nunique(); R['docs_con_refs']=C.SR.nunique()
topref=C.SR_ref.value_counts().head(15); topref.to_csv(O+'t_refs_top.csv')
fa=C.SR_ref.str.split(',').str[0].str.strip()
fa=fa[~fa.isin(['ANONYMOUS','NA',''])]
fa_c=C.assign(fa=fa).dropna(subset=['fa']).drop_duplicates(['SR','fa']).fa.value_counts().head(15); fa_c.to_csv(O+'t_autores_referenciados.csv')
# autores referenciados que también publican en el corpus
corpus_last={re.sub(r'[^A-Z]','',str(nm.get(i,'')).split(',')[0].upper()) for i in P.index}
# citas locales (documentos del corpus citados por otros del corpus)
D['SRu']=D.SR.str.upper()
loc=C[C.SR_ref.isin(set(D.SR))]
R['citas_locales']=len(loc); R['docs_citados_localmente']=loc.SR_ref.nunique()
json.dump(R,open(O+'resumen.json','w'),indent=1,ensure_ascii=False,default=str)
D.to_pickle(O+'D.pkl'); X.to_pickle(O+'X.pkl'); L.to_pickle(O+'L.pkl')
print(json.dumps(R,indent=1,ensure_ascii=False,default=str))
