# Standing on Leaders' Shoulders—or in Their Shadow? Replication materials

Replication package for *Standing on Leaders’ Shoulders—or in Their Shadow? A Transfer–Dependence Framework and a Feasibility Assessment of Leader-Collaboration Effects in Entrepreneurial WOM Research*.

The study builds a Web of Science–Scopus corpus on word of mouth (WOM/eWOM) in entrepreneurial and SME contexts (2015–2025), integrates it with BibFusion, screens it topically, disambiguates authors, classifies scientific leaders year by year with publication histories truncated at t − 1, identifies first collaborations with those leaders and verifies whether the corpus meets the preconditions of a staggered event study.

## Repository structure

| Path | Content |
|---|---|
| `data/screening_registry.csv` | The 366 screened records: inclusion decision (1/0), reason, exclusion category, decision source, term-rule scores (`wom_score`, `context_score`) and whether the decision was rule-based |
| `data/screening_prompt.md` | Instructions given to the language model for screening |
| `data/blind_rescreen_round1.csv` | Calibration round: first author's blinded screening of 150 records (115 rule-based + 35 random) |
| `data/blind_rescreen_round2.csv` | Measurement round: blinded screening of 50 records drawn at random from the 216 records not shown in round 1 |
| `data/processed/documents.csv` | The 101 documents: year, title, DOI, journal (normalised), document type, citations at extraction, source database, author keywords |
| `data/processed/document_author.csv` | Document–author table (author order, number of authors, `person_id`, name) after disambiguation |
| `data/processed/author_merge_review.csv` | Name pairs checked manually as possible variants of the same person |
| `data/processed/document_country.csv` | Countries per document (whole counting) |
| `data/processed/cited_references.csv` | Citing document → cited reference pairs |
| `code/` | Python scripts, numbered in execution order |
| `outputs/` | All tables and indicators produced by the scripts (`summary.json` holds every number reported in the article) |
| `figures/` | Figures 1–6: PNG and TIFF (300 dpi) and editable SVG/PDF (EPS for Figures 2–6) |

No e-mail addresses or other personal contact data are included. The co-authorship network (`outputs/coauthorship_network.gexf`) uses pseudonymous person identifiers.

## How to reproduce

**From the published tables (no licensed data needed):**

```bash
pip install -r requirements.txt          # Python >= 3.10
python code/03_indicators.py             # indicators, leaders, events, trajectories, references -> outputs/
python code/04_screening_reliability.py  # Cohen's kappa of both blinded screening rounds
python code/05_figures.py                # Figures 3-6
python code/06_figure2_flow.py           # Figure 2
python code/07_sensitivity_borderline.py # results without the four borderline highly cited documents
```

**From the source records (full pipeline):**

1. Retrieve the records with the queries below (run on 23 October 2026). Export WoS as *Full Record and Cited References* (plain text) and Scopus as CSV with all fields and references.
2. Integrate them with BibFusion (teaching notebook version 1.0, Google Colab; Britto, Robledo & Zuluaga, 2026, *Iberoamerican Journal of Science Measurement and Communication*, 6(1), https://doi.org/10.47909/ijsmc.342) and place the `All_*.csv` tables in `data/bibfusion/` (or set `BIBFUSION_DIR`).
3. Run `python code/02_build_tables.py`, which rebuilds every table in `data/processed/` from the BibFusion output, and then the scripts above.

Web of Science Core Collection (all editions), Topic field:

```
TS=("word of mouth" OR "word-of-mouth" OR "electronic word of mouth" OR eWOM OR "e-WOM" OR "online review*" OR "referral marketing" OR "customer referral*" OR "customer advocacy" OR "brand advocacy") AND TS=(entrepreneur* OR startup* OR "start-up*" OR "new venture*" OR "small business*" OR SME OR SMEs OR "small and medium*")
Refine: Publication Years = 2015-2025; Document Types = Article OR Review
```

Scopus:

```
TITLE-ABS-KEY("word of mouth" OR "word-of-mouth" OR "electronic word of mouth" OR ewom OR "e-WOM" OR "online review*" OR "referral marketing" OR "customer referral*" OR "customer advocacy" OR "brand advocacy") AND TITLE-ABS-KEY(entrepreneur* OR startup* OR "start-up*" OR "new venture*" OR "small business*" OR sme OR smes OR "small and medium*") AND PUBYEAR > 2014 AND PUBYEAR < 2026 AND (LIMIT-TO(DOCTYPE,"ar") OR LIMIT-TO(DOCTYPE,"re"))
```

Raw Web of Science and Scopus exports and the BibFusion tables derived from them are **not** redistributed because of database licence terms. Database records change over time, so re-running the queries later may return slightly different counts.

## Author disambiguation

BibFusion person identifiers produced 415 document–identifier links for 315 author positions, split one researcher into two profiles (Hamdani) and merged two co-authors into one ORCID profile (Yuan/Peluso). `02_build_tables.py` therefore re-identifies authors from the ordered author list of each document: names are normalised (accents, punctuation, case) and identical normalised names are treated as one person. Candidate variants sharing a surname and initial are listed in `data/processed/author_merge_review.csv`; all were checked and kept separate. Manual merges, if any are needed, go in `data/author_merges_manual.csv` (`variant_key,canonical_key`).

## Screening

A language model (see `data/screening_prompt.md`) classified each record as include, exclude or ambiguous with a justification. Ambiguous records were resolved by the term-count rule in `code/01_screening_term_rule.py` (115 records; the rule reproduces 111 of the 114 decisions labelled as rule-based in the registry) or by full reading (17).

Agreement with human judgement was measured in two rounds in which the first author screened records without access to the model decisions:

| Round | Records | Cohen's kappa | Observed agreement |
|---|---|---|---|
| 1 – calibration | 150 (all 115 rule-based + 35 random) | 0.12 | 58.7% |
| 2 – measurement | 50 new random records | 0.30 | 64.0% |

After round 1 the WOM-centrality rule was clarified in writing. In round 1, cells left blank were confirmed by the reviewer as "exclude"; later revisions of the round-1 file, made after aggregate feedback on the disagreements, are not used. The final corpus keeps the model-assisted decisions; disagreements are listed in `outputs/screening_disagreements_round*.csv`.

## Use of AI

Topical screening was assisted by a large language model (Claude, Anthropic); the model also supported programming and language editing. See the article for details.

## Licence

Code: MIT licence (see `LICENSE`). Derived data and figures: CC BY 4.0.
