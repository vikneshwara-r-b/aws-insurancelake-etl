# Second Well-Architected review (after the F3, F4, F18 and F19 changes)

This folder holds the output of the **Agent Toolkit Well-Architected Review skill**
(`aws/agent-toolkit-for-aws`, skill `aws-well-architected-review`), run inside Claude Code on
this repository at commit `08189ae`, after the F3, F4, F18 and F19 changes were committed.

- Run id: `20261129T190508Z-r2x7`. Review mode: full (261 best practices, Cloud Foundations included).
- Retrieval: `web_fetch` 261, `mcp_read` 0. Pages were fetched over HTTPS from docs.aws.amazon.com;
  the AWS MCP server was not used.
- `aws-well-architected-review-report.md`: the review report.
- `ledger/`: the evidence ledger, 73 files (`index.md`, shard files `S01.md` to `S69.md`,
  `spot-check.md`, `verification.md`, `baseline-comparison.md`).
- `comparison.md`: a separate comparison of the baseline and this review, prepared with Claude Code
  from the two runs (see below).

## Changes made to the original output

The files are otherwise unmodified. Findings, best-practice IDs and quoted evidence are
byte-for-byte as the skill produced them. The only changes are these redactions:

| Redaction | Report | Ledger |
|-----------|--------|--------|
| Absolute local path prefix `/Users/<name>/` replaced with `<local-path>/` | 2 | 0 |
| Line holding only the classification banner deleted | 1 | 1 (`index.md`) |
| Trailing classification marker (` — ` plus the classification word) removed from the title line, rest of title kept | 0 | 72 |
| AWS account ID replaced with `<ACCOUNT_ID>` | 0 | 0 |
| Email addresses | 0 | 0 |

`comparison.md` is unchanged apart from a two-line header (a note and a blank line) added above its
title, stating the commit it covers and how it was prepared.

## Limitations

- Not blind: the reviewer was given the baseline review for comparison, and HACKATHON.md (which summarises the changes) was in the reviewed repository.
- The fetch tool reports a page length but no truncation flag, so every ledger row says
  "truncated not reported".
- Page lengths come from a second verification read by a separate verifier subagent. The read
  proof is agent-checked, not machine-verified.
- A usage-limit error stopped 11 worker subagents (shards S38 to S48) before they wrote their
  shards; those shards were dispatched again in the same run.
- The orchestrator made a few corrections after reading the shard files, listed in the report's
  Coverage Audit: FND02-BP01, FND02-BP05, FND02-BP08 and FND02-BP10 were set from Partially
  Implemented to Cannot Determine (also noted in `ledger/verification.md`), and SEC07-BP02's reason
  gained its missing Impact/Likelihood pair. Separately, the SEC08-BP03 tail quote was corrected from
  the verifier's re-read to match the page exactly (`ledger/verification.md`).
- `ledger/baseline-comparison.md` was written by the reviewer as part of the run. `comparison.md` is
  separate and is not the skill's output.
- Paths in `comparison.md` refer to the original working folder: `./aws-well-architected-review-ledger/` corresponds to `ledger/` and `./aws-well-architected-review-report.md` to the report in this folder.

## Do not edit

These files are the "after" review evidence. They must not be edited after the commit that adds
them. Later reviews go in their own folders.
