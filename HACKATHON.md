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

- [ ] Baseline review committed
- [ ] "Before" evidence committed
- [x] F3 implemented and tested
- [x] F3 deployed to Dev
- [ ] F4 implemented and tested
- [ ] F12 implemented and tested
- [ ] F18 implemented
- [ ] F19 implemented
- [x] Live failure drill run after the change (alert email and DLQ replay; evidence in
  [hackathon/demo/after/](hackathon/demo/after/))
- [ ] Second review run
- [ ] Write-up and video submitted

## Links

- Baseline review: [hackathon/review-baseline/](hackathon/review-baseline/)
- Report: [aws-well-architected-review-report.md](hackathon/review-baseline/aws-well-architected-review-report.md)
- Evidence ledger: [ledger/](hackathon/review-baseline/ledger/)
