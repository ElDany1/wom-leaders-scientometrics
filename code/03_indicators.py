"""Indicators, historical leader classification, first-collaboration events, trajectories and
cited references. Runs only on the published tables in data/processed/ (no BibFusion needed).
Writes outputs/summary.json and outputs/*.csv, which feed the figures (05) and the manuscript."""
import os, re, json, itertools, unicodedata
import numpy as np, pandas as pd, networkx as nx
from scipy.special import zeta
from scipy.optimize import minimize_scalar

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PR = os.path.join(ROOT, 'data', 'processed')
O = os.environ.get('OUT_DIR', os.path.join(ROOT, 'outputs'))
os.makedirs(O, exist_ok=True)
EXTRACTION_YEAR = 2026  # citation counts were extracted in October 2026
YEARS = list(range(2015, 2026))

D = pd.read_csv(f'{PR}/documents.csv')
DA = pd.read_csv(f'{PR}/document_author.csv')
DC = pd.read_csv(f'{PR}/document_country.csv')
CI = pd.read_csv(f'{PR}/cited_references.csv')
EXCL = tuple(x for x in os.environ.get('EXCLUDE', '').split(';') if x)  # sensitivity: SR prefixes to drop
if EXCL:
    D, DA, DC, CI = (t[~t.SR.str.startswith(EXCL)] for t in (D, DA, DC, CI))
D['cpy'] = D.cited_by / (EXTRACTION_YEAR - D.year)
X = DA.merge(D[['SR', 'year', 'cited_by', 'cpy']], on='SR')
X['first'] = X.author_order == 1
names = DA.drop_duplicates('person_id').set_index('person_id').author_name
R = {}

# ---------------- production and impact
py = D.groupby('year').agg(documents=('SR', 'size'), citations=('cited_by', 'sum')).reindex(YEARS, fill_value=0)
py = py.join(pd.crosstab(D.year, D.database).reindex(YEARS, fill_value=0))
fy = X.groupby('person_id').year.min()
py['active_authors'] = X.groupby('year').person_id.nunique().reindex(YEARS, fill_value=0)
py['new_authors'] = fy.value_counts().reindex(YEARS, fill_value=0)
py.to_csv(f'{O}/annual.csv')
cagr = ((py.documents.loc[2023:2025].mean() / py.documents.loc[2015:2017].mean()) ** (1 / 8) - 1) * 100
R.update(documents=len(D), citations=int(D.cited_by.sum()), citations_mean=round(D.cited_by.mean(), 1),
         citations_median=float(D.cited_by.median()), uncited=int((D.cited_by == 0).sum()),
         h_index=int(sum(c >= i + 1 for i, c in enumerate(sorted(D.cited_by, reverse=True)))),
         cagr_3yr_means=round(cagr, 1), docs_2015_2019=int(py.documents.loc[2015:2019].sum()),
         docs_2020_2025=int(py.documents.loc[2020:2025].sum()),
         pct_since_2020=round(100 * py.documents.loc[2020:2025].sum() / len(D), 1),
         docs_2021_2025=py.documents.loc[2021:2025].tolist(),
         database=D.database.value_counts().to_dict(), document_type=D.document_type.value_counts().to_dict())

# ---------------- teams
team = D.SR.map(DA.groupby('SR').n_authors.first())
R.update(author_positions=len(DA), team_mean=round(team.mean(), 2), team_median=float(team.median()),
         single_authored=int((team == 1).sum()), pct_coauthored=round(100 * (team > 1).mean(), 1))

# ---------------- countries (whole counting: each country once per document)
cp = DC.country.value_counts()
cc = DC.merge(D[['SR', 'cited_by']], on='SR').groupby('country').cited_by.sum()
TC = pd.DataFrame({'documents': cp, 'citations': cc}).sort_values(['documents', 'citations'], ascending=False)
TC.to_csv(f'{O}/countries.csv')
nC = DC.groupby('SR').country.nunique()
R.update(countries=len(TC), docs_with_country=int(nC.size), pct_international=round(100 * (nC > 1).mean(), 1))

# ---------------- journals
TJ = D.groupby('journal').agg(documents=('SR', 'size'), citations=('cited_by', 'sum'),
                              quartile=('sjr_quartile', lambda s: (s[s != 'No SJR'].mode().iat[0] if (s != 'No SJR').any() else 'No SJR'))).sort_values(['documents', 'citations'], ascending=False)
TJ.to_csv(f'{O}/journals.csv')
R.update(journals=len(TJ), journals_one_doc=int((TJ.documents == 1).sum()), quartiles=D.sjr_quartile.value_counts().to_dict())

# ---------------- author keywords (harmonised spelling variants)
KW = {'ELECTRONIC WORD OF MOUTH': 'EWOM', 'ELECTRONIC WORD-OF-MOUTH': 'EWOM', 'E-WOM': 'EWOM', 'ELECTRONIC WORD OF MOUTH (EWOM)': 'EWOM',
      'ELECTRONIC WORD-OF-MOUTH (EWOM)': 'EWOM', 'WORD-OF-MOUTH': 'WORD OF MOUTH', 'WOM': 'WORD OF MOUTH', 'WORD OF MOUTH (WOM)': 'WORD OF MOUTH',
      'SMES': 'SME', 'SMALL AND MEDIUM ENTERPRISES': 'SME', 'SMALL AND MEDIUM-SIZED ENTERPRISES': 'SME', 'SMALL AND MEDIUM ENTERPRISES (SMES)': 'SME',
      'ONLINE REVIEW': 'ONLINE REVIEWS', 'ENTREPRENEUR': 'ENTREPRENEURSHIP', 'STARTUPS': 'START-UP', 'STARTUP': 'START-UP', 'START-UPS': 'START-UP'}
kw = D.author_keywords.dropna().str.upper().str.split(';').explode().str.strip()
kw = kw[kw.str.len() > 2].replace(KW)
kwd = pd.DataFrame({'SR': kw.index.map(D.SR), 'kw': kw.values}).drop_duplicates()
kwd.kw.value_counts().head(15).to_csv(f'{O}/keywords.csv')
R['keywords_top'] = kwd.kw.value_counts().head(8).to_dict()
D.sort_values('cited_by', ascending=False).head(10)[['SR', 'year', 'title', 'journal', 'cited_by', 'doi']].to_csv(f'{O}/top_documents.csv', index=False)

# ---------------- persons and Lotka
P = X.groupby('person_id').agg(docs=('SR', 'nunique'), first_author=('first', 'sum'), citations=('cited_by', 'sum'),
                               y0=('year', 'min'), y1=('year', 'max'))
P['name'] = names.reindex(P.index)
lot = P.docs.value_counts().sort_index()
R.update(persons=len(P), lotka={str(k): int(v) for k, v in lot.items()}, pct_one_doc=round(100 * (P.docs == 1).mean(), 1),
         persons_multi=int((P.docs >= 2).sum()))
x = P.docs.values.astype(float)
nll = lambda a: a * np.log(x).sum() + len(x) * np.log(zeta(a, 1))
fit = minimize_scalar(nll, bounds=(1.01, 8), method='bounded'); a_hat = fit.x
grid = np.linspace(1.05, 8, 4000); ll = np.array([nll(a) for a in grid])
ci = grid[ll - nll(a_hat) <= 1.92]  # profile-likelihood 95% CI
xo, yo = np.log(lot.index.values.astype(float)), np.log(lot.values.astype(float))
b, a0 = np.polyfit(xo, yo, 1); res = yo - (a0 + b * xo)
se = np.sqrt(res @ res / (len(xo) - 2) / ((xo - xo.mean()) ** 2).sum())
R['lotka_mle'] = dict(n=round(a_hat, 2), ci95=[round(ci.min(), 2), round(ci.max(), 2)], persons=len(x))
R['lotka_ols'] = dict(n=round(-b, 2), ci95=[round(-b - 4.303 * se, 2), round(-b + 4.303 * se, 2)], points=len(xo))
P.sort_values(['docs', 'citations'], ascending=False).to_csv(f'{O}/persons.csv')

# ---------------- co-authorship network
G = nx.Graph()
for sr, g in X.groupby('SR'):
    ids = list(g.person_id); G.add_nodes_from(ids)
    for a, b_ in itertools.combinations(ids, 2):
        G.add_edge(a, b_, w=G[a][b_]['w'] + 1 if G.has_edge(a, b_) else 1)
comps = sorted(nx.connected_components(G), key=len, reverse=True)
R['network'] = dict(nodes=G.number_of_nodes(), edges=G.number_of_edges(), density=round(nx.density(G), 4),
                    components=len(comps), largest=len(comps[0]), pct_largest=round(100 * len(comps[0]) / G.number_of_nodes(), 1),
                    isolates=sum(len(c) == 1 for c in comps), mean_degree=round(2 * G.number_of_edges() / G.number_of_nodes(), 2),
                    repeated_ties=sum(1 for *_, w in G.edges(data='w') if w > 1))
# pseudonymised network: person ids only, no names or e-mails
H = nx.Graph(); H.add_nodes_from(G.nodes(data=False)); H.add_edges_from((a, b_, {'weight': w}) for a, b_, w in G.edges(data='w'))
nx.set_node_attributes(H, P.docs.to_dict(), 'documents')
nx.write_gexf(H, f'{O}/coauthorship_network.gexf')

# ---------------- historical leader classification (publication histories up to t-1)
rows = []
for t in range(2016, 2026):
    Ht = X[X.year <= t - 1]
    st = Ht.groupby('person_id').agg(prod=('SR', 'nunique'), first=('first', 'sum'), y0=('year', 'min'), cit=('cpy', 'sum'))
    Gt = nx.Graph()
    for sr, g in Ht.groupby('SR'):
        ids = list(g.person_id); Gt.add_nodes_from(ids); Gt.add_edges_from(itertools.combinations(ids, 2))
    st['deg'] = pd.Series(dict(Gt.degree()))
    st['d_prod'] = st['prod'] >= 2; st['d_imp'] = st.cit >= st.cit.quantile(.9); st['d_aut'] = st['first'] >= 1
    st['d_net'] = st.deg >= st.deg.quantile(.9); st['d_pers'] = st.y0 <= t - 2
    nd = st[['d_prod', 'd_imp', 'd_aut', 'd_net', 'd_pers']].sum(axis=1)
    st['flex'] = (nd >= 2) & st.d_prod
    st['mod'] = (nd >= 3) & st.d_prod & st.d_aut & st.d_pers
    st['res'] = st.d_prod & st.d_imp & st.d_aut & st.d_pers & (st['first'] >= 2)
    for pid, r in st.iterrows():
        rows.append(dict(t=t, person_id=pid, flex=r.flex, mod=r['mod'], res=r.res))
L = pd.DataFrame(rows)
LY = L.groupby('t')[['flex', 'mod', 'res']].sum().reindex(range(2016, 2026), fill_value=0).astype(int)
LY.to_csv(f'{O}/leaders_by_year.csv')
R['leaders_unique'] = {k: int(L[L[k]].person_id.nunique()) for k in ['flex', 'mod', 'res']}
R['leaders_first_year'] = {k: (int(LY.index[LY[k] > 0].min()) if (LY[k] > 0).any() else None) for k in ['flex', 'mod', 'res']}
R['leaders_mod_names'] = sorted(names[L[L['mod']].person_id.unique()].tolist())
R['leaders_flex_names'] = sorted(names[L[L['flex']].person_id.unique()].tolist())

# ---------------- first collaborations with a prior leader
ev = []
for k in ['flex', 'mod', 'res']:
    lead = {(r.t, r.person_id) for r in L[L[k]].itertuples()}
    done = set()
    for sr, t in D.sort_values('year')[['SR', 'year']].itertuples(index=False):
        ids = list(X[X.SR == sr].person_id); Ls = [i for i in ids if (t, i) in lead]
        if not Ls:
            continue
        for i in ids:
            if i in Ls or i in done:
                continue
            # a first collaboration requires no earlier joint document with any of these leaders
            prior_docs = set(X[(X.person_id == i) & (X.year < t)].SR)
            if prior_docs & set(X[X.person_id.isin(Ls)].SR):
                continue
            done.add(i)
            pre = X[(X.person_id == i) & (X.year < t)]; post = X[(X.person_id == i) & (X.year > t)]
            ev.append(dict(definition=k, person_id=i, name=names[i], G=t, SR=sr, leaders='; '.join(names[Ls]),
                           pre_docs=pre.SR.nunique(), post_docs=post.SR.nunique(), post_years=2025 - t, pre_years=t - 2015))
E = pd.DataFrame(ev); E.to_csv(f'{O}/events.csv', index=False)
R['events'] = {k: dict(events=int((E.definition == k).sum()) if len(E) else 0,
                       documents=int(E[E.definition == k].SR.nunique()) if len(E) else 0,
                       years=sorted(E[E.definition == k].G.unique().tolist()) if len(E) else [],
                       with_pre=int(((E.definition == k) & (E.pre_docs > 0)).sum()) if len(E) else 0,
                       with_post=int(((E.definition == k) & (E.post_docs > 0)).sum()) if len(E) else 0,
                       leaders=sorted(set('; '.join(E[E.definition == k].leaders).split('; ')) - {''}) if len(E) else [])
               for k in ['flex', 'mod', 'res']}

# ---------------- trajectories of persons with >= 2 documents
M = P[P.docs >= 2].copy(); traj = []; pairs = []
for pid in M.index:
    s = X[X.person_id == pid].sort_values(['year', 'SR']); dl = list(dict.fromkeys(s.SR))
    co0 = set(X[(X.SR == dl[0]) & (X.person_id != pid)].person_id); seen = set(co0)
    for d in dl[1:]:
        co = set(X[(X.SR == d) & (X.person_id != pid)].person_id)
        pairs.append(dict(person_id=pid, name=names[pid], SR=d, year=int(s[s.SR == d].year.iloc[0]),
                          with_initial_coauthor=bool(co & co0), new_coauthors=';'.join(sorted(co - seen)),
                          n_new=len(co - seen), first_author=bool(s[s.SR == d]['first'].iloc[0])))
        seen |= co
    traj.append(dict(person_id=pid, name=names[pid], docs=len(dl), years=' → '.join(str(y) for y in s.drop_duplicates('SR').year)))
TP = pd.DataFrame(pairs); TP.to_csv(f'{O}/trajectory_pairs.csv', index=False)
pd.DataFrame(traj).to_csv(f'{O}/trajectories.csv', index=False)
new_ids = set(';'.join(TP.new_coauthors).split(';')) - {''}
R['trajectories'] = dict(persons=len(M), pairs=len(TP), unique_later_docs=int(TP.SR.nunique()),
                         pairs_with_initial=int(TP.with_initial_coauthor.sum()),
                         pct_pairs_with_initial=round(100 * TP.with_initial_coauthor.mean(), 1),
                         pairs_first_author=int(TP.first_author.sum()),
                         new_coauthor_links=int(TP.n_new.sum()), distinct_new_coauthors=len(new_ids))

# ---------------- cited references (normalised: first-author surname | year | source)
def key(s):
    s = unicodedata.normalize('NFKD', str(s).replace('‐', '-').replace('‑', '-')).encode('ascii', 'ignore').decode().upper()
    p = [x.strip() for x in s.split(',')]
    if len(p) < 3:
        return None
    sur = re.sub(r'[^A-Z-]', '', p[0].split(' ')[0]); yr = p[1]; j = re.sub(r'[^A-Z]', '', p[2])[:6]
    return None if sur in ('ANONYMOUS', '') or not yr.isdigit() else f'{sur}|{yr}|{j}'
C = CI.copy(); C['k'] = C.SR_ref.map(key); C = C.dropna(subset=['k']).drop_duplicates(['SR', 'k'])
lab = C.groupby('k').SR_ref.agg(lambda s: s.value_counts().index[0])
top = C.k.value_counts().head(12)
pd.DataFrame({'reference': lab[top.index].values, 'citing_documents': top.values}).to_csv(f'{O}/top_references.csv', index=False)
loc_keys = {key(s) for s in D.SR}
R['references'] = dict(docs_with_refs=int(C.SR.nunique()), pairs=len(C), distinct=int(C.k.nunique()),
                       mean_per_doc=round(len(C) / C.SR.nunique(), 1), local_citations=int(C.k.isin(loc_keys).sum()),
                       locally_cited_docs=int(C[C.k.isin(loc_keys)].k.nunique()))
json.dump(R, open(f'{O}/summary.json', 'w'), indent=1, ensure_ascii=False, default=str)
print(json.dumps(R, indent=1, ensure_ascii=False, default=str))
