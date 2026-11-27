# Screening instructions given to the language model

Model: Claude (Anthropic), used through the Claude application in October 2026.

The model received, for each record, the title, author keywords, Keywords Plus/index keywords and abstract, and instructions equivalent to the following, reconstructed from the inclusion rule applied in the screening:

> Decide whether the record belongs to a corpus on word of mouth in entrepreneurial contexts.
>
> **Include** the record only if both conditions hold:
> 1. **WOM is central**: word of mouth (WOM), electronic word of mouth (eWOM), online reviews or ratings, referrals, customer recommendations or advocacy are a central topic of the study — a main variable, the object of study or a key outcome — and not a passing mention.
> 2. **Entrepreneurial context**: the study is set in entrepreneurs, start-ups, new ventures, small businesses or small and medium-sized enterprises (SMEs/MSMEs).
>
> **Exclude** the record and give the category if: WOM is not central; there is no entrepreneurial or SME context; it is outside the study topic; it uses online reviews only as a data source (e.g., text mining) without studying WOM as a phenomenon; or it is an editorial or document without authors.
>
> If the title, keywords and abstract are not enough to decide, label the record **ambiguous**.
>
> Return: decision (include / exclude / ambiguous), exclusion category if applicable, and a one-sentence justification.

The per-record decisions and justifications are in `screening_registry.csv` (`included`, `reason_es`, `exclusion_category_es`, `decision_source_es` / `decision_source_en`).
