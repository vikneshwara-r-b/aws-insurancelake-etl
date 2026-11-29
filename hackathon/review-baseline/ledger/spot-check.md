# Spot-check — run 20261128T181248Z-q7m2

Fixed sample from the shard plan: the first BP of S01, S14, S21, S28, S35, S42, S49, S56, S63, S69 (positions ceil(i x 69 / 10)), plus the first 5 web_fetch rows in manifest order (every row is web_fetch because no aws___read_documentation reader was available). Each page was re-read with the web-fetch tool, and both recorded quotes were checked against it with the verbatim rule. The reviewing agent checked this sample; no program verified it.

| BP ID | shard | outcome quote found | tail quote found | length row / now | pass |
| --- | --- | --- | --- | --- | --- |
| SEC08-BP01 | S01 | yes | yes | 8793 / 8793 | pass |
| REL09-BP01 | S14 | yes | yes | 9141 / 9141 | pass |
| REL06-BP05 | S21 | yes | yes | 6393 / 6393 | pass |
| SEC01-BP01 | S28 | yes | yes | 7478 / 7478 | pass |
| REL01-BP04 | S35 | yes | yes | 8532 / 8532 | pass |
| REL12-BP01 | S42 | yes | yes | 8180 / 8180 | pass |
| COST04-BP01 | S49 | yes | yes | 7968 / 7968 | pass |
| SUS01-BP01 | S56 | yes | yes | 6328 / 6328 | pass |
| FND04-BP05 | S63 | yes | yes (spans the last two Resources sub-lists) | 11177 / 11177 | pass |
| FND07-BP01 | S69 | yes | yes | 16649 / 16649 | pass |
| FND01-BP01 | S58 | yes | yes | 19173 / 19173 | pass |
| FND01-BP02 | S58 | yes | yes | 15141 / 15141 | pass |
| FND01-BP03 | S58 | yes | yes | 16437 / 16437 | pass |
| FND01-BP04 | S58 | yes | yes | 17078 / 17078 | pass |
| FND02-BP01 | S59 | yes | yes | 18326 / 18326 | pass |

Totals: 15 sampled, 15 passed, 0 failed, 0 unreadable, 0 shards redone. The sample confirms that the sampled quotes are on their pages; it does not check every row.
