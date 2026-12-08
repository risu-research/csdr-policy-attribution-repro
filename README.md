# CSDR sponsor-policy attribution: reproducibility package

Research data and code for *When Trial Data Portals Move: Cross-Sponsor Policy Mismatches* (IEEE BIBM 2026, P283), by Moon Hwan Lee, RISU Institute.

[Version 1.1.0](https://doi.org/10.5281/zenodo.24961424) adds a [browser replay of archived policy lists](visibility/README.md) to the original [v1.0.0 archive](https://doi.org/10.5281/zenodo.24057242). The original source comparisons remain unchanged.

## Source comparisons

The package retrieves 15 exact Common Crawl WARC response records, verifies their SHA-256 digests, extracts ordered policy paragraphs and compares sponsor-page content.

| Comparison | Result |
| --- | --- |
| Lilly (August 2019) and Boehringer Ingelheim (83 seconds later) | 27/27 paragraphs match |
| Bayer (February 2023) and Sanofi (647 seconds later) | 25/25 match |
| ONO (September 2024) and UCB (October 2024) | 21/21 match |
| Six selected other-sponsor controls | 0/6 whole-policy matches |
| Roche across three capture dates | 19 paragraphs unchanged |
| Boehringer Ingelheim across two dates | 27 paragraphs unchanged |
| Bayer, 2020/2022 versus 2023 | 16 unchanged earlier paragraphs; none shared with the changed 2023 text |

The selected cases and controls describe the captured records. They do not estimate population prevalence.

## Browser replay

The supplementary study loads the same 15 archived HTML responses in Chromium with JavaScript disabled and enabled. In both modes, 11 policy lists had `display:none`, three had `display:block` but no layout rectangle because an ancestor was hidden, and one had a positive-area layout rectangle. All six captures in the three matched pairs lacked layout rectangles. The [data and replay instructions](visibility/README.md) distinguish HTML content, computed display and layout. Historical external dependencies were unavailable, and the replay cannot determine historical visitor exposure.

## Reproduce

Use Python 3.10 or later for the source comparisons. Internet access to Common Crawl is needed for the first download.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python reproduce.py all
python check_outputs.py
```

`python reproduce.py verify` reruns the source analysis with cached WARC files. `python reproduce.py manifest` prints the original archive coordinates. The verifier rejects missing or changed source records. See [independent origin verification](docs/INDEPENDENT_ORIGIN_CHECK.md) for the manual range-request procedure and the [browser replay guide](visibility/README.md) for the supplementary experiment.

## Contents

- `data/captures.csv`: exact source URLs, archive ranges, timestamps and digests for 15 records covering nine sponsor identities and 11 literal URLs.
- `src/repro.py`, `reproduce.py`, `check_outputs.py`: source recovery, parsing and comparison code.
- `expected/`: frozen reference comparisons and summary.
- `visibility/`: browser replay code, two observation tables, environment and instructions.
- `data/exploratory_route_14.csv`, `data/exploratory_route_5_sponsors.csv`: recorded October 28, 2026 route observations for 14 trials and five sponsors; complete historical HTTP responses were not preserved.
- `data/historical_wayback_leads.csv`: archive pointers to earlier Lilly and ONO pages.
- `tests/`: parser, source integrity and observation validation tests.
- `docs/CLAIM_EVIDENCE_MAP.md`: scope of the original paper evidence, including the earlier 19-page exploratory comparison whose complete HTML was not preserved.

## Citation and reuse

Cite the version used: [v1.1.0 DOI](https://doi.org/10.5281/zenodo.24961424). The [v1.0.0 DOI](https://doi.org/10.5281/zenodo.24057242) identifies the original frozen release. The source repository and subsequent versions are listed at https://github.com/risu-research/csdr-policy-attribution-repro.

Original code is MIT licensed and original derived metadata tables are CC0-1.0. Third-party CSDR HTML and WARC records are retrieved from Common Crawl and are not redistributed. No patient-level data are included. See `LICENSE` and `LICENSE-DATA`.
