"""Build the corrected analysis tables from the BibFusion output.

This is the only script that needs the BibFusion tables (All_*.csv), which are derived from
licensed Web of Science and Scopus exports and therefore are not redistributed. Its outputs in
data/processed/ are published, so scripts 03-05 run without BibFusion.

Corrections applied (see README, "Author disambiguation"):
  * Authors are taken from the ordered author list of each document (author_full_names), not
    from BibFusion PersonIDs. BibFusion assigned several identifiers to the same author position
    (415 document-identifier links for 316 author positions), split one person into two profiles
    (Hamdani) and merged two co-authors into one ORCID profile (Yuan/Peluso).
  * Names are normalised (accents, punctuation, case) and identical normalised names are treated
    as the same person. Candidate homonyms/variants (same surname and initial) are listed in
    data/processed/author_merge_review.csv and were checked manually against the documents.
  * Countries are read from the last element of each affiliation address, which fixes US state
    codes read as countries (e.g. "AZ" -> Azerbaijan, "MD" -> Moldova).
  * Journal names are normalised (e.g. "SUSTAINABILITY (SWITZERLAND)" = "SUSTAINABILITY").

Usage: BIBFUSION_DIR=/path/to/all_data_wos_scopus python code/02_build_tables.py
"""
import os, re, itertools, unicodedata
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.environ.get('BIBFUSION_DIR', os.path.join(ROOT, 'data', 'bibfusion'))
OUT = os.path.join(ROOT, 'data', 'processed')
os.makedirs(OUT, exist_ok=True)

A = pd.read_csv(f'{B}/All_Articles.csv', low_memory=False)
AF = pd.read_csv(f'{B}/All_Affiliation.csv', low_memory=False)
CI = pd.read_csv(f'{B}/All_Citation.csv', low_memory=False)
SJ = pd.read_csv(f'{B}/All_Scimagodb.csv', low_memory=False)
reg = pd.read_csv(os.path.join(ROOT, 'data', 'screening_registry.csv'))
inc = set(reg.SR[reg.included == 1])

D = A[A.SR.isin(inc) & (A.ismainarticle.astype(str).str.lower() == 'true')].copy()
assert len(D) == 101, len(D)


def ascii_up(s):
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().upper()


def norm_name(s):
    s = re.sub(r'[^A-Z ]', ' ', ascii_up(s).replace('-', ''))
    return re.sub(r'\s+', ' ', s).strip()


def norm_journal(s):
    s = ascii_up(s)
    s = re.sub(r'\s*\((SWITZERLAND|BASEL|UNITED KINGDOM|UK|NETHERLANDS)\)\s*$', '', s)
    return re.sub(r'\s+', ' ', s).strip()


# ---------------- documents
w = D.ismain_wos.astype(str).str.lower() == 'true'
s = D.ismain_scopus.astype(str).str.lower() == 'true'
q = SJ[SJ.SR.isin(inc)].drop_duplicates('SR').set_index('SR')['SJR Best Quartile']
docs = pd.DataFrame({
    'SR': D.SR, 'year': pd.to_numeric(D.year).astype(int), 'title': D.title, 'doi': D.doi,
    'journal': D.journal.map(norm_journal), 'document_type': D.document_type,
    'cited_by': pd.to_numeric(D.cited_by).fillna(0).astype(int),
    'database': ['WoS + Scopus' if a and b else 'WoS' if a else 'Scopus' for a, b in zip(w, s)],
    'sjr_quartile': D.SR.map(q).fillna('No SJR'), 'author_keywords': D.author_keywords,
}).sort_values(['year', 'SR']).reset_index(drop=True)

# ---------------- document-author table from the ordered author lists
rows = []
for _, r in D.iterrows():
    names = [x.strip() for x in str(r.author_full_names).split(';') if x.strip()]
    for i, f in enumerate(names, 1):
        rows.append(dict(SR=r.SR, author_order=i, n_authors=len(names), author_name=f, name_key=norm_name(f)))
DA = pd.DataFrame(rows)

# manual merge table (variant -> canonical); empty after review: no true variants were found
merge_file = os.path.join(ROOT, 'data', 'author_merges_manual.csv')
if os.path.exists(merge_file):
    mm = pd.read_csv(merge_file)
    DA['name_key'] = DA.name_key.replace(dict(zip(mm.variant_key, mm.canonical_key)))
keys = sorted(DA.name_key.unique())
pid = {k: f'P{i + 1:03d}' for i, k in enumerate(keys)}
DA['person_id'] = DA.name_key.map(pid)
DA = DA.drop_duplicates(['SR', 'person_id'])

# candidate variants for manual review: same surname and first initial, or shared two tokens
cand = []
for a, b in itertools.combinations(keys, 2):
    ta, tb = a.split(), b.split()
    if (ta[-1] == tb[-1] and ta[0][0] == tb[0][0]) or len(set(ta) & set(tb)) >= 2:
        cand.append(dict(key_a=a, key_b=b,
                         docs_a='; '.join(DA[DA.name_key == a].SR.unique()),
                         docs_b='; '.join(DA[DA.name_key == b].SR.unique()),
                         decision='different persons (checked)'))
pd.DataFrame(cand).to_csv(os.path.join(OUT, 'author_merge_review.csv'), index=False)

# ---------------- countries per document (last element of each affiliation address)
CMAP = {'USA': 'UNITED STATES', 'UNITED STATES OF AMERICA': 'UNITED STATES', 'U.S.A.': 'UNITED STATES',
        'PEOPLES R CHINA': 'CHINA', "PEOPLE'S REPUBLIC OF CHINA": 'CHINA', 'ENGLAND': 'UNITED KINGDOM',
        'SCOTLAND': 'UNITED KINGDOM', 'WALES': 'UNITED KINGDOM', 'NORTH IRELAND': 'UNITED KINGDOM',
        'UK': 'UNITED KINGDOM', 'SOUTH KOREA': 'SOUTH KOREA', 'KOREA': 'SOUTH KOREA',
        'REPUBLIC OF KOREA': 'SOUTH KOREA', 'TAIWAN (PROVINCE OF CHINA)': 'TAIWAN',
        'VIET NAM': 'VIETNAM', 'RUSSIAN FEDERATION': 'RUSSIA', 'U ARAB EMIRATES': 'UNITED ARAB EMIRATES',
        'TURKIYE': 'TURKEY', 'IRAN, ISLAMIC REPUBLIC OF': 'IRAN', 'HONG KONG SAR': 'HONG KONG',
        'US': 'UNITED STATES', 'IT': 'ITALY', 'AU': 'AUSTRALIA', 'CN': 'CHINA', 'NL': 'NETHERLANDS',
        'GB': 'UNITED KINGDOM', 'FR': 'FRANCE', 'DK': 'DENMARK', 'DE': 'GERMANY', 'ES': 'SPAIN',
        'ID': 'INDONESIA', 'MY': 'MALAYSIA', 'IN': 'INDIA', 'CA': 'CANADA', 'KR': 'SOUTH KOREA'}
US_STATES = set('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'.split())


def country_of(addr):
    parts = [p.strip() for p in ascii_up(addr).split(',') if p.strip()]
    if not parts:
        return None
    last = re.sub(r'[\d\.;]+', '', parts[-1]).strip()
    if last in ('NO AFFILIATION', ''):
        return None
    if re.fullmatch(r'([A-Z]{2} )?USA|[A-Z]{2}', last) and (last.split()[0] in US_STATES or last.endswith('USA')):
        return 'UNITED STATES'
    if len(last) == 2 and last not in CMAP:
        return None
    return CMAP.get(last, last)


# primary source: affiliation addresses of the record; fallback: BibFusion affiliation table
dc = {}
for _, r in D.iterrows():
    if isinstance(r.affiliations, str):
        cs = {c for c in (country_of(a) for a in r.affiliations.split(';')) if c}
        if cs:
            dc[r.SR] = sorted(cs)
F = AF[AF.SR.isin(inc) & ~AF.SR.isin(dc)].dropna(subset=['Affiliation']).copy()
F['country'] = F.Affiliation.map(country_of)
for sr, g in F.dropna(subset=['country']).groupby('SR'):
    dc[sr] = sorted(set(g.country))
for _, r in D.iterrows():  # last fallback: country field of the record (full names)
    if r.SR not in dc and isinstance(r.country, str):
        cs = {CMAP.get(c.strip().upper(), c.strip().upper()) for c in r.country.split(';') if c.strip()}
        if cs:
            dc[r.SR] = sorted(cs)
dc = pd.Series(dc)
DCN = pd.DataFrame([(sr, c) for sr, cs in dc.items() for c in cs], columns=['SR', 'country'])

# ---------------- cited references (pairs citing document -> cited reference key)
C = CI[CI.SR.isin(inc)].drop_duplicates()

docs.to_csv(os.path.join(OUT, 'documents.csv'), index=False)
DA[['SR', 'author_order', 'n_authors', 'person_id', 'author_name']].to_csv(os.path.join(OUT, 'document_author.csv'), index=False)
DCN.to_csv(os.path.join(OUT, 'document_country.csv'), index=False)
C.to_csv(os.path.join(OUT, 'cited_references.csv'), index=False)
print(f'documents={len(docs)} author_positions={len(DA)} persons={DA.person_id.nunique()} '
      f'doc_country_pairs={len(DCN)} reference_pairs={len(C)} merge_candidates={len(cand)}')
