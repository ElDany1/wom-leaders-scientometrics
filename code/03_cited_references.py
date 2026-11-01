"""Normalised cited references and local citations."""
import pandas as pd, re, json, unicodedata
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=os.environ.get('BIBFUSION_DIR',os.path.join(ROOT,'data','bibfusion'))
O=os.path.join(ROOT,'outputs')+'/'
FG=os.path.join(ROOT,'figures')+'/'
os.makedirs(O,exist_ok=True); os.makedirs(FG,exist_ok=True)
D=pd.read_pickle(O+'D.pkl'); C=pd.read_csv(f'{B}/All_Citation.csv'); C=C[C.SR.isin(set(D.SR))]
def key(s):
    s=unicodedata.normalize('NFKD',str(s).replace('‐','-').replace('‑','-')).encode('ascii','ignore').decode().upper()
    p=[x.strip() for x in s.split(',')]
    if len(p)<3: return None
    sur=re.sub(r'[^A-Z-]','',p[0].split(' ')[0]); yr=p[1]; j=re.sub(r'[^A-Z]','',p[2])[:6]
    if sur in ('ANONYMOUS','') or not yr.isdigit(): return None
    return f'{sur}|{yr}|{j}'
C['k']=C.SR_ref.map(key); C=C.dropna(subset=['k']).drop_duplicates(['SR','k'])
lab=C.groupby('k').SR_ref.agg(lambda s:s.value_counts().index[0])
top=C.k.value_counts().head(12); T=pd.DataFrame({'referencia':lab[top.index].values,'docs_que_citan':top.values}); T.to_csv(O+'t_refs_top.csv',index=False); print(T.to_string())
C['sur']=C.k.str.split('|').str[0]
au=C.drop_duplicates(['SR','sur']).sur.value_counts().head(12); print(au)
au.to_csv(O+'t_autores_referenciados.csv')
R=json.load(open(O+'resumen.json')); R['refs_norm_unicas']=int(C.k.nunique()); R['refs_norm_total']=len(C); R['refs_media_doc']=round(len(C)/C.SR.nunique(),1)
# citas locales normalizadas
loc_keys={key(s.replace(', ',', ',)) for s in D.SR}
R['docs_corpus_citados_por_corpus']=int(C[C.k.isin(loc_keys)].k.nunique()); R['citas_locales']=int(C.k.isin(loc_keys).sum())
json.dump(R,open(O+'resumen.json','w'),indent=1,ensure_ascii=False); print({k:R[k] for k in ['refs_norm_unicas','refs_norm_total','refs_media_doc','docs_corpus_citados_por_corpus','citas_locales']})
