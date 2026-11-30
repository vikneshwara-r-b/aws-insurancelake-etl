# No File Left Behind

Entry for the AWS "Let the Agent Review You" hackathon, built on a fork of AWS InsuranceLake ETL.

## The story

When a file lands in the InsuranceLake Collect bucket, an S3 event invokes the `etl-trigger`
Lambda, which starts the ETL state machine. If that Lambda fails, AWS retries it twice and then
discards the event. There is no dead-letter queue, no alarm and no notification, so the uploaded
file can vanish from the pipeline without anyone being told.

## Scope

Findings come from the baseline review in [hackathon/review-baseline/](hackathon/review-baseline/).

- **F3 (main fix):** the trigger Lambda has no dead-letter queue, on-failure destination or alarm.
- **F4:** no alarms, so failures reach no human.
- **F12 (only if time allows):** no Glue or Step Functions timeouts.
- **F18 (small extra):** owner and expires-on tags.
- **F19 (small extra):** a failure playbook for "file landed, no table".

## Status

- [x] Baseline review committed
- [x] "Before" evidence committed
- [x] F3 implemented and tested
- [x] F3 deployed to Dev
- [x] F4 implemented and tested
- [x] F4 deployed to Dev and drilled with a bad-data file (FAILED email and state-machine-failed
  alarm email; evidence in [hackathon/demo/after-f4/](hackathon/demo/after-f4/))
- [ ] F12 implemented and tested
- [x] F18 implemented (tags in code and tests; not shown on deployed resources)
- [x] F19 implemented ([Troubleshooting Missing Data](docs/troubleshooting_missing_table.md))
- [x] Live failure drill run after the change (alert email and DLQ replay; evidence in
  [hackathon/demo/after/](hackathon/demo/after/))
- [x] Second review run (code at `08189ae`; [hackathon/review-after/](hackathon/review-after/))
- [ ] Write-up and video submitted

## Links

- Baseline review: [hackathon/review-baseline/](hackathon/review-baseline/)
- Report: [aws-well-architected-review-report.md](hackathon/review-baseline/aws-well-architected-review-report.md)
- Evidence ledger: [ledger/](hackathon/review-baseline/ledger/)
- Second review and comparison: [hackathon/review-after/](hackathon/review-after/)
- Design decisions: [docs/decisions/0001-no-silent-trigger-failures.md](docs/decisions/0001-no-silent-trigger-failures.md)
