# Sources and departures

Observed 2026-11-20. Methods literature ideas marked "lane" were pinned by research lane
2026-11-20, not rechecked; ideas marked "local" are this bundle's own unverified restatement
from the citation alone. Agent skill commit SHAs and repository licenses below were verified
against GitHub on 2026-11-20. Ideas only are restated. No upstream text, code, prompt or
fixture was copied; all prose, scripts and fixtures here are original.
Recheck trigger: a new revision of a listed skill, or a real source where the map missed a
key, a join trap or drift.

## Methods literature

| Source | Idea restated | Local use |
| --- | --- | --- |
| Kimball, "Declaring the Grain" (2003) | Lane: declare the grain first | Step 3 writes the grain sentence before `keys` |
| Rostin et al., WebDB 2009 | Lane: value inclusion is necessary, not sufficient, for a foreign key; a person confirms | `joins` reports candidates only |
| Jiang and Naumann, HoPF, 2019 | Local: key and foreign key discovery as a ranked candidate problem | Key and join results are ranked, never confirmed |
| Abedjan, Golab and Naumann, VLDB Journal 2015 | Lane: a taxonomy of data profiling tasks | `survey`, `keys` and `joins` split the profiling work |
| Gebru et al., Datasheets for Datasets, arXiv 1803.09010 | Local: document how data was made and its caveats | Table fields for coverage, freshness and caveats |
| Data Package v2 Table Schema | Lane: `primaryKey`, `foreignKeys` and `missingValues` | Dictionary fields for keys, relationships and missing codes |
| Wretblad et al., arXiv 2408.04691 | Lane: generated column descriptions help; ambiguous columns need experts | Meaning status separates `inferred` from `sme-confirmed` |
| Akidau et al., VLDB 2015 | Lane: event time and processing time differ | Event and load time are separate dictionary fields |
| Little, 2021, missing-data assumptions | Lane: missing-data assumptions; local: MAR and MNAR cannot be separated from data alone | Missingness is recorded as an assumption with its basis |

## Agent skills

| Source | Revision | License | Idea restated (lane) | Local departure |
| --- | --- | --- | --- | --- |

Research found no existing skill that ships tools for grain and key inference, join
discovery by value overlap, drift across multi-file drops, or re-checking dictionary claims.
That is a search result as of the observation date, not a proof.
