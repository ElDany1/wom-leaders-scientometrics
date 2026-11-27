"""Sensitivity check: re-run all indicators without the four highly cited borderline documents
(Liang et al., 2015; Lin et al., 2018; Palalic et al., 2021; Zhang & Luo, 2023)."""
import os, subprocess, json, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, 'outputs', 'sensitivity_borderline')
env = dict(os.environ, OUT_DIR=out, EXCLUDE='LIANG TP, 2016;LIN MF, 2018;PALALIC R, 2021;ZHANG MX, 2023')
subprocess.run([sys.executable, os.path.join(ROOT, 'code', '03_indicators.py')], env=env, check=True, stdout=subprocess.DEVNULL)
R = json.load(open(os.path.join(out, 'summary.json')))
print({k: R[k] for k in ['documents', 'citations', 'persons', 'pct_one_doc', 'leaders_unique', 'leaders_first_year']}, R['events']['mod'])
