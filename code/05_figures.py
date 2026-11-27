"""Figures 3-6 from outputs/ (PNG, TIFF 300 dpi, SVG, PDF, EPS). Every value is read from the
outputs of 03_indicators.py; nothing is typed by hand."""
import os, json, math
import numpy as np, pandas as pd, networkx as nx, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(ROOT, 'outputs'); PR = os.path.join(ROOT, 'data', 'processed'); FG = os.path.join(ROOT, 'figures')
os.makedirs(FG, exist_ok=True)
BLUE, ORANGE, AQUA, INK, MUTED, GRID = '#1d4e89', '#d55e00', '#0f7a5a', '#1f2937', '#4b5563', '#e5e7eb'
plt.rcParams.update({'font.family': 'Liberation Sans', 'svg.fonttype': 'none', 'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'font.size': 12, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID,
                     'axes.axisbelow': True, 'legend.fontsize': 11})
R = json.load(open(f'{O}/summary.json'))


def save(name, **kw):
    for ext in ('.png', '.svg', '.pdf', '.eps'):
        plt.savefig(os.path.join(FG, name + ext), dpi=300, facecolor='white', **kw)
    Image.open(os.path.join(FG, name + '.png')).convert('RGB').save(os.path.join(FG, name + '.tif'), dpi=(300, 300), compression='tiff_lzw')
    plt.close()


def title_name(s):
    return ' '.join('-'.join(p.capitalize() for p in w.split('-')) if w.isupper() else w for w in str(s).replace('‐', '-').split())


# ---------------- Figure 3: annual production and authors
T = pd.read_csv(f'{O}/annual.csv').set_index('year')
fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5))
yrs = T.index.values; bot = np.zeros(len(yrs))
for col, c, lab, h in [('WoS + Scopus', BLUE, 'WoS and Scopus', ''), ('WoS', ORANGE, 'WoS only', '///'), ('Scopus', AQUA, 'Scopus only', '...')]:
    a.bar(yrs, T[col], bottom=bot, color=c, width=.72, label=lab, edgecolor='white', linewidth=1.2, hatch=h); bot += T[col].values
for x_, v in zip(yrs, T.documents):
    a.text(x_, v + .3, str(v), ha='center', va='bottom', fontsize=11, color=INK)
a.set_title('(a) Documents per year and source database', loc='left', fontsize=13, color=INK)
a.set_ylabel('Documents'); a.set_xticks(yrs); a.tick_params(axis='x', rotation=45); a.legend(frameon=False, loc='upper left'); a.grid(axis='x', visible=False)
b.plot(yrs, T.active_authors, color=BLUE, lw=2.4, marker='o', ms=7, label='Active authors')
b.plot(yrs, T.new_authors, color=ORANGE, lw=2.4, marker='s', ms=7, ls='--', label='First-time authors in the corpus')
b.set_title('(b) Active and first-time authors per year', loc='left', fontsize=13, color=INK)
b.set_ylabel('Authors (disambiguated)'); b.set_xticks(yrs); b.tick_params(axis='x', rotation=45); b.legend(frameon=False, loc='upper left'); b.set_ylim(0, None)
plt.tight_layout(); save('Figure_3_annual_production')

# ---------------- Figure 4: co-authorship network
DA = pd.read_csv(f'{PR}/document_author.csv'); P = pd.read_csv(f'{O}/persons.csv').set_index('person_id')
G = nx.read_gexf(f'{O}/coauthorship_network.gexf')
leaders = set(pd.read_csv(f'{O}/leaders_by_year.csv').columns) and set()
L = pd.read_csv(f'{O}/events.csv')
names = DA.drop_duplicates('person_id').set_index('person_id').author_name
lead_names = set(R['leaders_mod_names']); leaders = {p for p in G if names[p] in lead_names}
multi = set(P.index[P.docs >= 2])
comps = sorted(nx.connected_components(G), key=len, reverse=True)
pos = {}; y = 0; ncol = 11
for r in [comps[i:i + ncol] for i in range(0, len(comps), ncol)]:
    h = max(math.sqrt(len(c)) for c in r) * 0.42 + 0.35; x_ = 0
    for c in r:
        w_ = math.sqrt(len(c)) * 0.42 + 0.35
        p = {list(c)[0]: np.array([0., 0.])} if len(c) == 1 else nx.kamada_kawai_layout(G.subgraph(c), scale=w_ * 0.42)
        for n, v in p.items():
            pos[n] = np.array([x_ + w_ / 2 + v[0], y - h / 2 + v[1]])
        x_ += w_ + 0.12
    y -= h + 0.12
fig, ax = plt.subplots(figsize=(12, 8.6)); ax.axis('off')
nx.draw_networkx_edges(G, pos, ax=ax, edge_color='#6b7280', width=[1.0 + 1.6 * (d.get('weight', 1) - 1) for *_, d in G.edges(data=True)])
others = [n for n in G if n not in multi]
nx.draw_networkx_nodes(G, pos, nodelist=others, node_size=22, node_color='#4b5563', ax=ax, linewidths=0)
m2 = [n for n in multi if n not in leaders]
nx.draw_networkx_nodes(G, pos, nodelist=m2, node_size=[60 * P.docs[n] for n in m2], node_color=BLUE, ax=ax, edgecolors='white', linewidths=.8)
ld = [n for n in leaders if n in G]
nx.draw_networkx_nodes(G, pos, nodelist=ld, node_size=[60 * P.docs[n] for n in ld], node_color=ORANGE, ax=ax, edgecolors='white', linewidths=.8)
placed = []
for n in sorted(multi, key=lambda n: -pos[n][1]):
    x0, y0 = pos[n]; t = title_name(names[n]).split()[-1]
    dy = 0.15
    if any(abs(x0 - px) < 0.55 and abs(y0 + dy - py) < 0.12 for px, py in placed):
        dy = -0.17
    placed.append((x0, y0 + dy))
    ax.text(x0, y0 + dy, t, fontsize=10.5, ha='center', va='bottom' if dy > 0 else 'top', color=INK,
            bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=1), zorder=5)
hl = [Line2D([], [], marker='o', ls='', color=ORANGE, ms=11, label='Leader (moderate definition, any year)'),
      Line2D([], [], marker='o', ls='', color=BLUE, ms=10, label='Author with ≥ 2 documents'),
      Line2D([], [], marker='o', ls='', color='#4b5563', ms=6, label='Author with 1 document'),
      Line2D([], [], color='#6b7280', lw=1.2, label='Co-authorship tie')]
ax.legend(handles=hl, frameon=False, loc='upper center', bbox_to_anchor=(.5, 0.0), ncol=4, fontsize=12)
plt.tight_layout(); save('Figure_4_coauthorship_network', bbox_inches='tight')

# ---------------- Figure 5: historical leaders
LY = pd.read_csv(f'{O}/leaders_by_year.csv').set_index('t')
ev = R['events']['mod']
fig, ax = plt.subplots(figsize=(9, 4.8))
for col, c, lab, mk, ls in [('flex', BLUE, 'Flexible', 'o', '-'), ('mod', ORANGE, 'Moderate (main)', 's', '--'), ('res', AQUA, 'Restrictive', '^', ':')]:
    ax.plot(LY.index, LY[col], color=c, lw=2.4, marker=mk, ms=8, label=lab, ls=ls)
ax.axvspan(2024.55, 2025.6, color='#e5e7eb', zorder=0)
ax.text(2025.38, LY.values.max() * 0.5, f"{ev['events']} first collaborations\nin {ev['documents']} documents", rotation=90, ha='center', va='center', fontsize=10.5, color=INK)
ax.set_xticks(LY.index); ax.set_ylabel('Leaders classified in year t')
ax.set_xlabel('Year t (publication histories up to t − 1; citations at extraction)')
ax.legend(frameon=False, title='Leader definition', title_fontsize=11, loc='upper left'); ax.set_ylim(0, LY.values.max() + 2); ax.set_xlim(2015.6, 2025.7)
plt.tight_layout(); save('Figure_5_historical_leaders')

# ---------------- Figure 6: trajectories of authors with >= 2 documents
DOC = pd.read_csv(f'{PR}/documents.csv').set_index('SR')
X = DA.merge(DOC[['year']], left_on='SR', right_index=True)
M = P[P.docs >= 2].copy(); M['name'] = [title_name(names[i]) for i in M.index]
M = M.sort_values(['docs', 'name'], ascending=[True, False])
fig, ax = plt.subplots(figsize=(10, 6))
for i, pid in enumerate(M.index):
    s = X[X.person_id == pid].sort_values(['year', 'SR']); dl = list(dict.fromkeys(s.SR))
    co0 = set(X[(X.SR == dl[0]) & (X.person_id != pid)].person_id); xs = []; cnt = {}
    for j, d in enumerate(dl):
        yr = int(DOC.year[d]); off = cnt.get(yr, 0); cnt[yr] = off + 1; xx = yr + 0.24 * off - (0.12 if (s.year == yr).sum() > 1 else 0)
        fa = int(s[s.SR == d].author_order.iloc[0]) == 1
        col = MUTED if j == 0 else (ORANGE if set(X[(X.SR == d) & (X.person_id != pid)].person_id) & co0 else BLUE)
        ax.scatter(xx, i, s=120, marker='o' if fa else 'D', facecolors=col if fa else 'white', edgecolors=col, linewidths=2.2, zorder=3)
        xs.append(xx)
    ax.plot([min(xs), max(xs)], [i, i], color='#d1d5db', lw=2, zorder=1)
ax.set_yticks(range(len(M))); ax.set_yticklabels(M.name, fontsize=11); ax.set_xticks(range(2015, 2026)); ax.set_xlim(2014.6, 2025.9); ax.grid(axis='y', visible=False)
hl = [Line2D([], [], marker='o', ls='', color=MUTED, ms=9, label='First document in the corpus'),
      Line2D([], [], marker='o', ls='', color=ORANGE, ms=9, label='Later, with an initial co-author'),
      Line2D([], [], marker='o', ls='', color=BLUE, ms=9, label='Later, without initial co-authors'),
      Line2D([], [], marker='o', ls='', mfc=INK, mec=INK, ms=9, label='Filled circle = first author'),
      Line2D([], [], marker='D', ls='', mfc='white', mec=INK, ms=8, label='Open diamond = other position')]
ax.legend(handles=hl, frameon=False, fontsize=10.5, loc='upper left', bbox_to_anchor=(0, -.08), ncol=3)
plt.tight_layout(); save('Figure_6_trajectories', bbox_inches='tight')
print('figures ok')
