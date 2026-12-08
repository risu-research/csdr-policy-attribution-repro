# Policy-list layout in archived CSDR pages

Supplement to *When Trial Data Portals Move: Cross-Sponsor Policy Mismatches* (IEEE BIBM 2026, P283). The original source comparisons are archived at [v1.0.0](https://doi.org/10.5281/zenodo.24057242).

## Results

The same 15 selected Common Crawl captures were replayed in Chromium with JavaScript disabled and enabled (30 conditions). Both modes gave the following counts:

| Policy-list observation | Captures |
| --- | ---: |
| Computed `display:none` | 11 |
| Computed `display:block`, hidden ancestor, no layout rectangle | 3 |
| Computed `display:block`, positive-area layout rectangle | 1 |

The six captures in the three matched cross-sponsor pairs had no layout rectangles. All extracted policy paragraphs belonged to the selected list. The December 7, 2026 replay agrees with the November 27, 2026 observations on computed display, presence of a layout rectangle and text length (90 field comparisons).

The replay used the preserved HTML with external dependencies unavailable. All JavaScript-enabled conditions produced script errors. The observations describe the local replay of selected captures; historical display and applicant exposure remain unknown. Counts refer to 15 sources, each tested twice.

## Reproduce

From the repository root:

```sh
python -m pip install -r visibility/requirements.txt
python visibility/replay.py
python visibility/replay.py --cache cache/warc --output visibility-replay --fetch --chromium /usr/bin/chromium
```

The first command after installation checks the frozen tables and source manifest. The replay obtains the exact WARC ranges and verifies the recorded hashes and policy paragraph digests before loading HTML. Omit `--fetch` when all pinned WARC files are already in the cache. Use an empty output path and a Chromium binary matching `visibility/environment.json` where possible.

Run archived web scripts in a disposable, network-isolated environment without credentials. Browser requests and service workers are blocked by the replay. Chromium sandboxing is enabled by default; `--isolated-no-sandbox` is available for a separately isolated container. The verified local run used this option. The December run used preserved WARC files; fresh origin retrieval depends on Common Crawl availability.

## Data

`observations.csv` records 30 December replay conditions. `archived.csv` retains the three comparison fields from the November audit. `environment.json` records the tested software versions. Both tables use `record_id` from `../data/captures.csv`. Boolean fields use `True` and `False`; text length is the DOM `textContent.length` (UTF-16 code units). `rect_count` counts client rectangles, `positive_area` tests the bounding rectangle, and `display_none_ancestor` records a computed `display:none` on an ancestor. Paragraph counts describe the extracted policy and the selected list. `script_errors` and `blocked_requests` are counts observed during page loading.

Source code: MIT. Original derived tables: CC0-1.0. Original third-party HTML and WARC bytes are retrieved from Common Crawl and are not included.
