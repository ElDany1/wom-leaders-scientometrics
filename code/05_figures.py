"""Figures 3-6 (PNG, TIFF 300 dpi, SVG, PDF, EPS)."""
import json, numpy as np, pandas as pd, networkx as nx, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O=os.path.join(ROOT,'outputs')+'/'
FG=os.path.join(ROOT,'figures')+'/'
os.makedirs(FG,exist_ok=True)
BLUE='#2a78d6'; ORANGE='#eb6834'; AQUA='#1baf7a'; INK='#1f2937'; MUTED='#6b7280'; GRID='#e5e7eb'
import matplotlib as _m
def save(name,**kw):
    for ext in ('.png','.svg','.pdf','.eps'):
        plt.savefig(FG+name+ext,dpi=300,**kw)
    from PIL import Image
    im=Image.open(FG+name+'.png').convert('RGB'); im.save(FG+name+'.tif',dpi=(300,300),compression='tiff_lzw')
plt.rcParams.update({'font.family':'Liberation Sans','svg.fonttype':'none','pdf.fonttype':42,'ps.fonttype':42,'font.size':10.5,'axes.edgecolor':MUTED,'axes.labelcolor':INK,'xtick.color':MUTED,'ytick.color':MUTED,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':GRID,'grid.linewidth':.8,'axes.axisbelow':True})
T=pd.read_csv(O+'t_anual.csv').set_index('year')
# --- Figura 3
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.6))
yrs=T.index.values; bot=np.zeros(len(yrs))
for col,c,lab,h in [('Ambas',BLUE,'WoS and Scopus',''),('Solo WoS',ORANGE,'WoS only','///'),('Solo Scopus',AQUA,'Scopus only','...')]:
    a.bar(yrs,T[col],bottom=bot,color=c,width=.72,label=lab,edgecolor='white',linewidth=1.5,hatch=h); bot+=T[col].values
for x,v in zip(yrs,T.docs): a.text(x,v+.3,str(v),ha='center',va='bottom',fontsize=9,color=INK)
a.set_title('(a) Documents per year and source database',loc='left',fontsize=11.5,color=INK); a.set_ylabel('Documents'); a.set_xticks(yrs); a.tick_params(axis='x',rotation=45); a.legend(frameon=False,fontsize=9,loc='upper left'); a.grid(axis='x',visible=False)
b.plot(yrs,T.autores_activos,color=BLUE,lw=2,marker='o',ms=6,label='Active authors')
b.plot(yrs,T.autores_nuevos,color=ORANGE,lw=2,marker='s',ms=6,label='New authors (first publication in the corpus)',ls='--')
b.set_title('(b) Active and new authors per year',loc='left',fontsize=11.5,color=INK); b.set_ylabel('Author identifiers'); b.set_xticks(yrs); b.tick_params(axis='x',rotation=45); b.legend(frameon=False,fontsize=9,loc='upper left'); b.set_ylim(0,None)
plt.tight_layout(); save('Figure_3_annual_production',facecolor='white'); plt.close()
# --- Figura 4 líderes
LY=pd.read_csv(O+'t_lideres_anual.csv').set_index('t')
fig,ax=plt.subplots(figsize=(8.5,4.4))
for col,c,lab,mk,ls in [('flex',BLUE,'Flexible','o','-'),('mod',ORANGE,'Moderate (main)','s','--'),('res',AQUA,'Restrictive','^',':')]:
    ax.plot(LY.index,LY[col],color=c,lw=2,marker=mk,ms=7,label=lab,ls=ls)
ax.axvspan(2024.55,2025.6,color='#f3f4f6',zorder=0); ax.text(2025.42,5.0,'9 first collaborations with a prior leader',rotation=90,ha='center',va='center',fontsize=8,color=INK)
ax.set_xticks(LY.index); ax.set_ylabel('Leaders classified in year t'); ax.set_xlabel('Year t (classification with data up to t − 1)')
ax.legend(frameon=False,title='Leader definition',title_fontsize=9.5,fontsize=9.5,loc='upper left'); ax.set_ylim(0,15); ax.set_xlim(2015.6,2025.7)
plt.tight_layout(); save('Figure_5_historical_leaders',facecolor='white'); plt.close()
# --- Figura 5 red
G,comps,P=pd.read_pickle(O+'red.pkl')
L=pd.read_pickle(O+'L.pkl'); leaders=set(L[L['mod']].PersonID)
multi=set(P.index[P.docs>=2])
from matplotlib.lines import Line2D
comps=sorted(comps,key=len,reverse=True)
ncol=11; pos={}; cell=1.0; row_h=[]; 
import math
rows=[comps[i:i+ncol] for i in range(0,len(comps),ncol)]
y=0
for r in rows:
    h=max(math.sqrt(len(c)) for c in r)*0.42+0.35
    x=0
    for c in r:
        sub=G.subgraph(c); w=math.sqrt(len(c))*0.42+0.35
        if len(c)==1: p={list(c)[0]:np.array([0.,0.])}
        else: p=nx.kamada_kawai_layout(sub,scale=w*0.42)
        for n,v in p.items(): pos[n]=np.array([x+w/2+v[0],y-h/2+v[1]])
        x+=w+0.12
    y-=h+0.12
fig,ax=plt.subplots(figsize=(12,8.5)); ax.axis('off')
nx.draw_networkx_edges(G,pos,ax=ax,edge_color='#c7cbd1',width=[0.6+1.4*(d['w']-1) for *_,d in G.edges(data=True)])
others=[n for n in G if n not in multi]
nx.draw_networkx_nodes(G,pos,nodelist=others,node_size=12,node_color='#9ca3af',ax=ax,linewidths=0)
m2=[n for n in multi if n not in leaders]
nx.draw_networkx_nodes(G,pos,nodelist=m2,node_size=[45*P.docs[n] for n in m2],node_color=BLUE,ax=ax,edgecolors='white',linewidths=.8)
ld=[n for n in leaders if n in G]
nx.draw_networkx_nodes(G,pos,nodelist=ld,node_size=[45*P.docs[n] for n in ld],node_color=ORANGE,ax=ax,edgecolors='white',linewidths=.8)
def short(n):
    if n=='ORCID:0000-0003-4018-9429': return 'Yuan/Peluso†'
    s=str(P.nombre[n])
    if ',' in s: f,l=s.split(',',1); s=l.strip().split(' ')[-1].title()
    else: s=s.split(' ')[-1].title()
    return s
done=set()
for n in multi:
    t=short(n)
    if t in done: continue
    done.add(t); x_,y_=pos[n]
    below = t in ('Yuan','Men','Neirotti')
    ax.text(x_,y_-0.16 if below else y_+0.14,t,fontsize=8.5,ha='center',va='top' if below else 'bottom',color=INK,bbox=dict(boxstyle='round,pad=0.12',fc='white',ec='none',alpha=.85))
hl=[Line2D([],[],marker='o',ls='',color=ORANGE,ms=9,label='Leader (moderate definition, any year)'),Line2D([],[],marker='o',ls='',color=BLUE,ms=8,label='Researcher with ≥ 2 documents'),Line2D([],[],marker='o',ls='',color='#9ca3af',ms=5,label='Researcher with 1 document')]
ax.legend(handles=hl,frameon=False,loc='upper center',bbox_to_anchor=(.5,0.0),ncol=3,fontsize=9.5)
R=json.load(open(O+'resumen.json'))['red']
plt.tight_layout(); save('Figure_4_coauthorship_network',facecolor='white',bbox_inches='tight'); plt.close()
# --- Figura 6 trayectorias de investigadores con >=2 documentos
X=pd.read_pickle(O+'X.pkl'); A=pd.read_csv(O+'t_autonomia.csv')
A=A.sort_values(['docs','nombre'],ascending=[True,False]).reset_index(drop=True)
fig,ax=plt.subplots(figsize=(9.5,6.2))
for i,r in A.iterrows():
    s=X[X.PersonID==r.PersonID].sort_values(['year','SR']); docs=list(dict.fromkeys(s.SR)); co0=set(X[(X.SR==docs[0])&(X.PersonID!=r.PersonID)].PersonID)
    ys=[]
    cnt={}
    for j,d in enumerate(docs):
        y=int(s[s.SR==d].year.iloc[0]); off=cnt.get(y,0); cnt[y]=off+1; x=y+0.18*off
        fa=bool(s[s.SR==d]['first'].iloc[0])
        if j==0: col=MUTED
        else:
            co=set(X[(X.SR==d)&(X.PersonID!=r.PersonID)].PersonID); col=ORANGE if co&co0 else BLUE
        ax.scatter(x,i,s=95,marker='o' if fa else 'D',facecolors=col if fa else 'white',edgecolors=col,linewidths=2,zorder=3)
        ys.append(x)
    ax.plot([min(ys),max(ys)],[i,i],color=GRID,lw=2,zorder=1)
def lab(r):
    s=str(r.nombre)
    if ',' in s: f,l=s.split(',',1); s=f.title()+' '+l.strip().title()
    else: s=s.title()
    if r.PersonID=='ORCID:0000-0003-4018-9429': return 'Mixed ID Yuan/Peluso †'
    return s+(' *' if r.PersonID.startswith('OA:A5000272161') else '')
ax.set_yticks(range(len(A))); ax.set_yticklabels([lab(r) for _,r in A.iterrows()],fontsize=9); ax.set_xticks(range(2015,2026)); ax.set_xlim(2014.6,2025.9); ax.grid(axis='y',visible=False)
hl=[Line2D([],[],marker='o',ls='',color=MUTED,ms=8,label='First document in the corpus'),Line2D([],[],marker='o',ls='',color=ORANGE,ms=8,label='Later, with an initial co-author'),Line2D([],[],marker='o',ls='',color=BLUE,ms=8,label='Later, without initial co-authors'),Line2D([],[],marker='o',ls='',mfc=INK,mec=INK,ms=8,label='Filled = first author'),Line2D([],[],marker='D',ls='',mfc='white',mec=INK,ms=7,label='Open diamond = other position')]
ax.legend(handles=hl,frameon=False,fontsize=8.5,loc='upper left',bbox_to_anchor=(0,-.09),ncol=3)
plt.tight_layout(); save('Figure_6_trajectories',facecolor='white',bbox_inches='tight'); plt.close()
print('ok')
