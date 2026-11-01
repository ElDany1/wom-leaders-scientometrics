"""Field-weighted term-count rule used to resolve ambiguous screening records.

Each record was first classified (include / exclude / ambiguous) by an LLM applying the
inclusion rule described in the article. Ambiguous records were resolved as follows:
  WOM score     = 3*title + 2*author keywords + 1*abstract matches of the WOM pattern
  Context score = same weights for the entrepreneurial/SME pattern
  include if WOM >= 3 and context >= 3; exclude if WOM <= 1 or context <= 1;
  otherwise decided by author consensus after full reading.
Final decisions are stored in data/screening_registry.csv.
"""
import re
import pandas as pd

WOM = re.compile(r"WORD[- ]OF[- ]MOUTH|\bE-?WOMS?\b|\bWOM\b|\bNWOM\b|REFERRALS?\b|\bRECOMMEND(ATION)?S?\b|INTENTION TO RECOMMEND|ADVOCA(CY|TES?)\b|(ONLINE|CUSTOMER|CONSUMER|USER|YELP|PRODUCT) (REVIEWS?|RATINGS?)\b|\bREVIEWERS?\b")
CTX = re.compile(r"ENTREPRENEUR|START-?UPS?\b|NEW VENTURES?|SMALL (AND MEDIUM[- ]SIZED )?(BUSINESS|FIRM|ENTERPRISE)|\bM?SMES?\b|SMALL[- ]AND[- ]MEDIUM|MICRO[- ]?(ENTERPRISE|BUSINESS)|\bUMKM\b|LOCAL BUSINESS|FAMILY BUSINESS")

def _count(rx, text):
    return 0 if pd.isna(text) else len(rx.findall(str(text).upper()))

def scores(title, keywords, abstract):
    w = 3 * _count(WOM, title) + 2 * _count(WOM, keywords) + _count(WOM, abstract)
    e = 3 * _count(CTX, title) + 2 * _count(CTX, keywords) + _count(CTX, abstract)
    return w, e

def resolve(title, keywords, abstract):
    w, e = scores(title, keywords, abstract)
    if w >= 3 and e >= 3:
        return 1
    if w <= 1 or e <= 1:
        return 0
    return None  # author consensus

if __name__ == "__main__":
    print(resolve("Online reviews and SME survival", "eWOM; SMEs", "We study online reviews of small businesses."))
