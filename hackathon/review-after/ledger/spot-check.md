# Spot-check — run 20261129T190508Z-r2x7

Fixed sample (known from the shard plan before any row was written): the first BP of S01 and of the shards at ceil(i × 69 / 10) for i = 2..10 (S14, S21, S28, S35, S42, S49, S56, S63, S69), plus the first 5 web_fetch rows in manifest order (FND01-BP01, FND01-BP02, FND01-BP03, FND01-BP04, FND02-BP01). No page_unreadable rows exist. Each sampled page was re-read fresh over HTTPS with a web-fetch tool that reports the page length; the quotes were checked against the raw page by the verbatim rule. Agent-checked, not machine-verified. (In addition, every one of the 261 pages was re-read once during the verification pass; see verification.md.)

| BP ID | shard | outcome quote found | tail quote found | total_length row / now | pass |
|---|---|---|---|---|---|
| REL01-BP01 | S01 | yes | yes | 9892 / 9892 | yes |
| REL11-BP05 | S14 | yes | yes | 7921 / 7921 | yes |
| OPS04-BP01 | S21 | yes | yes (anti-pattern found) | 12038 / 12038 | yes |
| SEC03-BP01 | S28 | yes | yes (anti-pattern found) | 13457 / 13457 | yes |
| SEC10-BP01 | S35 | yes | yes | 8910 / 8910 | yes |
| PERF04-BP05 | S42 | yes | yes | 6775 / 6775 | yes |
| COST05-BP04 | S49 | yes | yes | 4850 / 4850 | yes |
| SUS03-BP01 | S56 | yes | yes (anti-pattern found) | 7836 / 7836 | yes |
| FND04-BP05 | S63 | yes | yes | 11177 / 11177 | yes |
| FND07-BP01 | S69 | yes | yes | 16649 / 16649 | yes |
| FND01-BP01 | S58 | yes | yes | 19173 / 19173 | yes |
| FND01-BP02 | S58 | yes | yes | 15141 / 15141 | yes |
| FND01-BP03 | S58 | yes | yes | 16437 / 16437 | yes |
| FND01-BP04 | S58 | yes | yes | 17078 / 17078 | yes |
| FND02-BP01 | S59 | yes | yes | 18326 / 18326 | yes |

Totals: 15 sampled, 15 passed, 0 failed, 0 unreadable, 0 shards redone.
