# Research evidence and reproduction scope

| Observation | Evidence | Reproduction scope |
| --- | --- | --- |
| 15 WARC responses covering nine sponsor identities and 11 literal URLs | `data/captures.csv` | Exact byte-range recovery and digest verification |
| Lilly/BI (2019), Bayer/Sanofi (2023), ONO/UCB (2024) | Six original WARC records | Ordered HTML policy paragraphs: 27/27, 25/25 and 21/21 respectively |
| Six selected other-sponsor controls | Recorded comparison pairs | 0/6 complete policy matches |
| Roche across three dates; BI across two dates | Original WARC records | 19 and 27 unchanged paragraphs, respectively |
| Bayer 2020/2022 and 2023 | Original WARC records | 16 unchanged earlier paragraphs; none shared with the changed 2023 policy |
| Earlier own-sponsor pages for Lilly and ONO and Bayer transition timing | `data/historical_wayback_leads.csv` | Dated archive pointers; earlier response bytes are outside the frozen WARC set |
| 14 trial routes across five sponsors | October 28, 2026 observation tables | Recount recorded labels; complete historical HTTP responses were not retained |
| 19 sponsor pages and 171 exploratory pairs | Paper's exploratory comparison | Complete source HTML was not preserved |
| Policy-list layout | `visibility/observations.csv` | 30 local Chromium conditions on the 15 original captures |

The original policy comparisons count HTML paragraph elements after excluding a retirement notice where present. The selected cases and controls describe the archived captures. The browser replay adds computed display and layout evidence under a documented local environment. Historical browser dependencies, applicant exposure and request outcomes remain unknown.
