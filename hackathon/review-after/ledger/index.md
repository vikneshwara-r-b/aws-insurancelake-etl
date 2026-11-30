# Evidence ledger — InsuranceLake Well-Architected Review (second review, after "No File Left Behind")


- Workload: InsuranceLake (aws-insurancelake-etl at commit 08189ae875fe61fd6d7a994289b9ac3ed612ab79 + aws-insurancelake-infrastructure at ca036b7), single-account dev quickstart, us-east-2
- Run id: 20261129T190508Z-r2x7
- Review mode: full (261 best practices, Cloud Foundations included)

Each `Snn.md` file holds the rows of one shard (at most 5 best practices). A row gives the BP's URL, its retrieval_method, the read proof (length reported by the fetch tool, or "length not reported"; the fetch tool reports no truncation flag, so the row says "truncated not reported"), a verbatim opening quote and a verbatim tail quote from the BP page, any matched anti-pattern, the status, the risk level for gap rows, the workload evidence, the reason, and a recommendation for gap rows. `spot-check.md` holds the fixed re-read sample. `baseline-comparison.md` compares this run with the earlier review the user supplied (`hackathon/review-baseline/`). No lens was applied, so there is no `lens.md`. Pages were read by one worker subagent per shard with its WebFetch tool; the reviewing agent checked every shard file; no program verified them.
