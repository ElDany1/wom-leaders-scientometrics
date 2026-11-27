"""Agreement between the first author's blinded screening and the LLM-assisted decisions.

Round 1 (calibration): data/blind_rescreen_round1.csv - 150 records (all 115 rule-based decisions
          + 35 random); cells left blank were confirmed by the reviewer as 'Excluir'.
Round 2 (measurement): data/blind_rescreen_round2.csv - 50 records drawn at random from the 216
          records not shown in round 1, screened after the WOM-centrality rule was clarified.
Output: outputs/screening_reliability.json, outputs/screening_disagreements_round*.csv"""
import os, json
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(ROOT, 'outputs'); os.makedirs(O, exist_ok=True)
reg = pd.read_csv(os.path.join(ROOT, 'data', 'screening_registry.csv'))[['SR', 'included']]
MAP = {'INCLUIR': 1, 'INCLUDE': 1, 'EXCLUIR': 0, 'EXCLUDE': 0}


def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b); po = (a == b).mean()
    pe = sum((a == k).mean() * (b == k).mean() for k in (0, 1))
    return (po - pe) / (1 - pe), po


res = {}
for rnd in (1, 2):
    B = pd.read_csv(os.path.join(ROOT, 'data', f'blind_rescreen_round{rnd}.csv')).merge(reg, on='SR', how='left')
    B['human'] = B.decision_human.astype(str).str.strip().str.upper().map(MAP)
    d = B.dropna(subset=['human']); k, po = kappa(d.human.astype(int), d.included)
    res[f'round{rnd}'] = dict(n=len(B), n_definite=len(d), kappa=round(k, 3), agree_pct=round(100 * po, 1),
                              human_include=int(d.human.sum()), model_include=int(d.included.sum()),
                              disagreements=int((d.human != d.included).sum()),
                              confusion={f'human{h}_model{m}': int(((d.human == h) & (d.included == m)).sum()) for h in (0, 1) for m in (0, 1)})
    B[B.human != B.included].to_csv(os.path.join(O, f'screening_disagreements_round{rnd}.csv'), index=False)
json.dump(res, open(os.path.join(O, 'screening_reliability.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
