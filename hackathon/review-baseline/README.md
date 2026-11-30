# Baseline Well-Architected review (before any change)

This folder holds the output of the **Agent Toolkit Well-Architected Review skill**
(`aws/agent-toolkit-for-aws`, skill `aws-well-architected-review`), run inside Claude Code on
this repository at commit `179c6c7`, before any hackathon change was made.

- Retrieval: `web_fetch` against the AWS Well-Architected Framework pages. The AWS MCP server was
  not used.
- `aws-well-architected-review-report.md`: the review report.
- `ledger/`: the evidence ledger (`index.md`, shard files `S01.md` to `S69.md`, `spot-check.md`).

## Changes made to the original output

The files are otherwise unmodified. Findings, best-practice IDs and quoted evidence are
byte-for-byte as the skill produced them. The only changes are these redactions:

| Redaction | Report | Ledger |
|-----------|--------|--------|
| Absolute local path prefix `/Users/<name>/` replaced with `<local-path>/` | 2 | 0 |
| Line holding only the classification banner deleted | 1 | 1 (`index.md`) |
| Trailing classification marker (` — ` plus the classification word) removed from the title line, rest of title kept | 0 | 70 |
| AWS account ID replaced with `<ACCOUNT_ID>` | 0 | 0 |
| Email addresses | 0 | 0 |

## Do not edit

These files are the "before" evidence. They must not be edited after the commit that adds them.
Later reviews go in their own folders.
