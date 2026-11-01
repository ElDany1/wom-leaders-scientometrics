# Standing on Leaders' Shoulders—or in Their Shadow? Replication materials

Replication package for the article *Standing on Leaders' Shoulders—or in Their Shadow? A Longitudinal Analysis of Scientific Collaboration, Career Development, and Autonomy in Entrepreneurial WOM Research*.

The study builds a Web of Science–Scopus corpus on word of mouth (WOM/eWOM) in entrepreneurial and SME contexts (2015–2025), integrates it with [BibFusion](https://github.com/ladmepaz/bibfusion), screens it topically, classifies scientific leaders year by year using only information available up to t − 1, identifies first collaborations with those leaders, and verifies whether the corpus meets the preconditions of a staggered event study.

## Repository structure

| Path | Content |
|---|---|
| `data/screening_registry.csv` | The 366 screened records with the inclusion decision (1/0), the reason and the decision source |
| `data/processed/` | Aggregated tables behind every figure and table of the article, summary indicators and the co-authorship network (`.gexf`, opens in Gephi) |
| `code/` | Python scripts, numbered in execution order |
| `figures/` | Figures 1–6: PNG, TIFF (300 dpi) and editable SVG/PDF/EPS |

Raw Web of Science and Scopus exports and the BibFusion output tables are **not** redistributed because of database licence terms.

## How to reproduce

1. **Retrieve the records** with the exact queries in Supplementary Table S2 (Web of Science Core Collection, Topic field; Scopus, TITLE-ABS-KEY), 2015–2025, articles and reviews. Export WoS as *Full Record and Cited References* (plain text) and Scopus as CSV with all fields and references.
2. **Integrate them with BibFusion** (teaching notebook version 1.0) and place the resulting `All_*.csv` tables in `data/bibfusion/` (or set the environment variable `BIBFUSION_DIR`).
3. **Install dependencies**: `pip install -r requirements.txt` (Python ≥ 3.10).
4. **Run the scripts in order**:

```bash
python code/02_indicators_leaders_events.py   # indicators, leaders, events -> outputs/
python code/03_cited_references.py            # cited references and local citations
python code/04_trajectories_autonomy.py       # repeat-author trajectories
python code/05_figures.py                     # Figures 3-6
python code/06_figure2_flow.py                # Figure 2
```

`code/01_screening_term_rule.py` documents the term-count rule used to resolve ambiguous screening records; final decisions are already stored in `data/screening_registry.csv`. Figure 1 is drawn directly as SVG (`figures/Figure_1_framework.svg`).

Database records change over time, so re-running the queries on a later date may return slightly different counts.

## Use of AI

Topical screening was assisted by a large language model (Claude, Anthropic) and every decision was reviewed by the authors; see the article for details.

## Licence

Code: MIT licence (see `LICENSE`). Derived data and figures: CC BY 4.0.

## Citation

[PENDING: add the article citation once published]

## Anonymous review

For double-anonymous peer review, share an anonymised copy of this repository (for example through anonymous.4open.science) and replace it with the public link after acceptance.
