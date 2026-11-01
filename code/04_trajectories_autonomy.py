"""Continuity, expansion and authorship of repeat identifiers."""
import pandas as pd, json
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=os.environ.get('BIBFUSION_DIR',os.path.join(ROOT,'data','bibfusion'))
O=os.path.join(ROOT,'outputs')+'/'
FG=os.path.join(ROOT,'figures')+'/'
os.makedirs(O,exist_ok=True); os.makedirs(FG,exist_ok=True)
X=pd.read_pickle(O+'X.pkl'); P=pd.read_csv(O+'t_multi.csv',index_col=0)
rows=[]
for pid,r in P.iterrows():
    s=X[X.PersonID==pid].sort_values(['year','SR'])
    docs=list(dict.fromkeys(s.SR)); first=docs[0]
    co0=set(X[(X.SR==first)&(X.PersonID!=pid)].PersonID)
    later=docs[1:]; seen=set(co0); rep=0; new=0; nw=0; fa=0; wo=0
    for d in later:
        co=set(X[(X.SR==d)&(X.PersonID!=pid)].PersonID)
        if co & co0: rep+=1
        else: wo+=1
        n=co-seen; new+=len(n); seen|=co
        fa+=int(s[s.SR==d]['first'].iloc[0])
    rows.append(dict(PersonID=pid,nombre=r.nombre,docs=len(docs),trayectoria=r.trayectoria,posteriores=len(later),con_coautor_inicial=rep,sin_coautor_inicial=wo,nuevos_coautores=new,primer_autor_posterior=fa,
                     primer_autor_inicial=bool(s[s.SR==first]['first'].iloc[0]), coautores_iniciales=len(co0)))
T=pd.DataFrame(rows); T.to_csv(O+'t_autonomia.csv',index=False); print(T.to_string())
S=dict(investigadores=len(T),posteriores=int(T.posteriores.sum()),con_coautor_inicial=int(T.con_coautor_inicial.sum()),sin_coautor_inicial=int(T.sin_coautor_inicial.sum()),
       nuevos_coautores=int(T.nuevos_coautores.sum()),primer_autor_posterior=int(T.primer_autor_posterior.sum()),
       todos_con_inicial=int((T.sin_coautor_inicial==0).sum()), alguno_sin_inicial=int((T.sin_coautor_inicial>0).sum()))
print(S); R=json.load(open(O+'resumen.json')); R['autonomia']=S; json.dump(R,open(O+'resumen.json','w'),indent=1,ensure_ascii=False)
