# "After" evidence: DLQ, alarm, email and replay drill

Captures of the Dev deployment (single account, us-east-2) after the F3/F4 change was deployed, and of
the failure drill that followed. Account identifiers, bucket account segments, the topic owner, the
subscription endpoint, the source IP and principal IDs are masked.

Drill method (same as the "before" test in `../before/silent-failure/`): `SFN_STATE_MACHINE_ARN` on
`dev-insurancelake-etl-trigger` was set to `does-not-exist` in the console, a file was uploaded to the
Collect bucket, the trigger failed, then the variable was restored and the event was replayed from the
dead-letter queue with `hackathon/demo/replay_dlq.py`.

## Index

| File | What it shows | What it proves |
|------|---------------|----------------|
| `a01_cfn_update_complete.png` | CloudFormation: stack `Dev-InsuranceLakeEtlStepFunctions` in `UPDATE_COMPLETE`. The "Created time" column reads 2026-11-29 09:33:23 UTC+0530; the update time is not shown | The change was deployed to the Dev stack |
| `a02_dev-insurancelake-etl-trigger_lamba_async_invocation.png` | `dev-insurancelake-etl-trigger` asynchronous invocation: maximum age of event 6 hours, retry attempts 2, dead-letter queue service Amazon SQS, queue `dev-insurancelake-etl-trigger-dlq` | F3: the trigger now has a DLQ (compare `../before/healthy-baseline/08_lambda_no_dlq.png`: None) |
| `a03_cloudwatch_alarms.png` | CloudWatch Alarms (1): `dev-insurancelake-etl-trigger-dlq-not-empty`, state OK, actions enabled, last state update 2026-11-29 16:09:27 (UTC), condition `ApproximateNumberOfMessag…` 1 datapoint within 1 minute | F3/F4: an alarm exists on the DLQ (compare `../before/healthy-baseline/12_cloudwatch_no_alarm.png`: 0 alarms) |
| `a04_dev-insurancelake-etl-failure-alerts_sns_subcriptions.png` | SNS topic `dev-insurancelake-etl-failure-alerts` (display name "InsuranceLake ETL Failure Alerts", Standard): Subscriptions (1), protocol EMAIL, status Confirmed (endpoint masked) | F4: the new alert topic has a confirmed human subscriber |
| `a05_dev-insurancelake-etl-trigger-dlq_sqs.png` | SQS Queues (1): `dev-insurancelake-etl-trigger-dlq`, Standard, created 2026-11-29T21:37+05:30, 0 messages available, 0 in flight, encryption AWS Key Management Service key (SSE-KMS) | F3: the DLQ exists, is KMS encrypted and is empty before the drill |
| `a08_-a_lambda_env_var_added_bogus_value.png` | `dev-insurancelake-etl-trigger` environment variables (3): `SFN_STATE_MACHINE_ARN` = `does-not-exist`. The panel reads "Last fetched 29/11/2026, 12:18:21 GMT+5:30" | Drill setup: the trigger is pointed at an invalid state machine. See note 1 |
| `a08-b_upload_claim_data.png` | CloudShell (us-east-2): `aws s3 cp resources/syntheticgeneral-policy-data.csv` to the Collect bucket under `SyntheticGeneralData/PolicyData/`, and the `upload:` confirmation | Drill trigger: a file lands in the Collect bucket. See note 2 |
| `a09_sqs_dlq_one_message.png` | SQS: `dev-insurancelake-etl-trigger-dlq` with 1 message available, 0 in flight | F3: the failed event was kept, not dropped |
| `a10_sqs_poll_message.png` | DLQ "Send and receive messages": message `627a610d-…` sent 2026-11-29T22:23+05:30, receive count 3. Body is the raw S3 event: `ObjectCreated:CompleteMultipartUpload`, eventTime `2026-11-29T16:50:23.311Z`, key `SyntheticGeneralData/PolicyData/syntheticgeneral-policy-data.csv`, size 10500341 | F3: the DLQ holds the original S3 event, enough to replay it |
| `a11_cloudwatch_logs_runtime_error.png` | Log group `/aws/lambda/dev-insurancelake-etl-trigger`, filter `RuntimeError`, UTC: three `[ERROR] RuntimeError: Step Function StartExecution failed: ... (InvalidArn) ... 'Invalid ARN prefix: does-not-exist'` events at 16:50:27.668Z, 16:51:31.548Z, 16:53:44.437Z (`lambda_handler.py`, line 288) | The initial attempt and both Lambda retries failed before the event went to the DLQ |
| `a12_cloudwatch_alarm_in_alarm_state.png` | CloudWatch Alarms (1): `dev-insurancelake-etl-trigger-dlq-not-empty`, state In alarm, last state update 2026-11-29 16:56:27 (UTC) | F3/F4: the alarm fired on the dead-lettered event |
| `a13_cloudwatch_alarm_alert_email.png` | Email from "InsuranceLake ETL Failure Alerts" (the SNS no-reply sender), received 10:26 PM: `ALARM: "dev-insurancelake-etl-trigger-dlq-not-empty" in US East (Ohio)`, state change OK -> ALARM, timestamp Sunday 29 November, 2026 16:56:27 UTC, metric `AWS/SQS` `ApproximateNumberOfMessagesVisible`, `QueueName = dev-insurancelake-etl-trigger-dlq`, period 60 s, Maximum, notBreaching, with the alarm description telling the reader to fix the cause and replay | F4: the failure reached a human by email (compare the "before" test: no alarm, no email) |
| `a14_restore_sfn_arn_in_lambda_env_var.png` | "Successfully updated the function dev-insurancelake-etl-trigger"; `SFN_STATE_MACHINE_ARN` = the ARN of `dev-insurancelake-etl-state-machine` (account masked); last fetched 29/11/2026, 22:42:22 GMT+5:30 | Drill cleanup: the cause was fixed before the replay |
| `a15_terminal_output_run.png` | CloudShell (us-east-2), `.venv`: `replay_dlq.py --queue-name dev-insurancelake-etl-trigger-dlq --function-name dev-insurancelake-etl-trigger --dry-run` lists the policy file with its original InvalidArn error, summary "received 1, replayed 0, ignored by handler 0, failed 0 (dry run: nothing invoked or deleted)"; the real run prints "OK ... syntheticgeneral-policy-data.csv: replayed; message deleted", summary "received 1, replayed 1, ignored by handler 0, failed 0" | Recovery: the replay script re-invoked the trigger and deleted the message only after success |
| `a16_a_sfn_executions.png` | State machine `dev-insurancelake-etl-state-machine` (Standard): 2 executions, both Succeeded. `syntheticgeneral-policy-datacsv-20261129165023311000`: start Nov 29, 2026, 22:53:22, end 23:00:22 (local), duration 00:06:59.486. The second row is the earlier healthy-baseline claim run (11:24:19 to 11:28:29) | The replayed event started a new execution that succeeded. The execution name carries the original event time (16:50:23.311), so it is the dead-lettered event, not a new upload |
| `a16_b_sfn_graph.png` | Graph view of execution `syntheticgeneral-policy-datacsv-20261129165023311000`: Collect Glue job, Cleanse Glue job, entity match choice (default branch), success job audit Lambda, success SNS publish and Succeeded state are green; the failure branch did not run | The replayed file went through the full pipeline |
| `a16_c_athena_results.png` | Athena (workgroup `insurancelake`): `select * from syntheticgeneraldata_consume.policydata limit 100`, Completed, Results (100); synthetic policy rows, `customerno` masked as `****` | The policy data is queryable in the Consume layer. The visible columns do not tie the rows to the replayed execution |
| `a17-a_sqs_dev-insurancelake-etl-trigger-dlq_zero_messages.png` | SQS: `dev-insurancelake-etl-trigger-dlq`, 0 messages available, 0 in flight | The DLQ is empty after the replay |
| `a17-b_cloudwatch_alarm_ok_state.png` | CloudWatch Alarms (1): `dev-insurancelake-etl-trigger-dlq-not-empty`, state OK, last state update 2026-11-29 17:25:27 (UTC) | The alarm returned to OK after the replay. See note 3 |

There are no captures numbered a06 or a07.

## Timeline

Only times that can be read in the images. Times are as displayed; no time was estimated.

| Event | Time as displayed | Time zone as displayed | Source |
|-------|-------------------|------------------------|--------|
| DLQ created | 2026-11-29T21:37 | UTC+05:30 | a05, a09, a17-a |
| Alarm state OK (before the drill) | 2026-11-29 16:09:27 | UTC | a03 |
| Bogus value visible in the console | Last fetched 29/11/2026, 12:18:21 | GMT+5:30 | a08_-a (see note 1) |
| File uploaded | not visible | not visible | a08-b |
| S3 event time | 2026-11-29T16:50:23.311Z | UTC | a10 |
| RuntimeError logged (1 of 3) | 2026-11-29T16:50:27.668Z | UTC | a11 |
| RuntimeError logged (2 of 3) | 2026-11-29T16:51:31.548Z | UTC | a11 |
| RuntimeError logged (3 of 3) | 2026-11-29T16:53:44.437Z | UTC | a11 |
| Message in DLQ (sent) | 2026-11-29T22:23 | UTC+05:30 | a10 |
| Alarm datapoint above threshold | 29/11/26 16:54:00 | UTC | a13 |
| Alarm OK -> ALARM | 2026-11-29 16:56:27 | UTC | a12, a13 |
| Alert email received | 10:26 PM | unknown | a13 |
| `SFN_STATE_MACHINE_ARN` restored | Last fetched 29/11/2026, 22:42:22 | GMT+5:30 | a14 |
| Replay dry run and replay | not visible | not visible | a15 |
| Replayed execution started | Nov 29, 2026, 22:53:22 | local (the same page shows the creation date as UTC+05:30) | a16_a |
| Replayed execution ended | Nov 29, 2026, 23:00:22 | local (as above) | a16_a |
| DLQ empty | not visible | not visible | a17-a |
| Alarm ALARM -> OK | 2026-11-29 17:25:27 | UTC | a17-b |

Durations (both end points from images in the same time zone):
- First to last failed attempt: 16:50:27.668Z to 16:53:44.437Z (UTC, a11) = 3 min 16.769 s.
- S3 event time to alarm: 16:50:23.311Z (UTC, a10) to 16:56:27 (UTC, a12) = 6 min 3.689 s.
- Alarm in ALARM: 16:56:27 (UTC, a12) to 17:25:27 (UTC, a17-b) = 29 min 0 s.
- Replayed execution: 22:53:22 to 23:00:22 (local, a16_a); the console shows the duration as 00:06:59.486.

Time zone note: the images mix UTC (CloudWatch, S3 event, alarm email body) and UTC+05:30 (SQS,
Lambda, Step Functions). They do not contradict each other: the last failed attempt at
16:53:44.437Z is 22:23:44 at UTC+05:30, the same minute in which a10 shows the message sent to the
DLQ. The email client shows 10:26 PM without a time zone, so it is not used for any duration.

## Notes

1. `a08_-a` shows "Last fetched 29/11/2026, 12:18:21 GMT+5:30", which is earlier than the DLQ's
   creation time (21:37 at UTC+05:30, a05). The participant states this capture was taken during the
   drill. Independently of that capture, a11 (three `does-not-exist` InvalidArn errors at 16:50 to
   16:53 UTC) and the dry run in a15 show the bogus value was in effect at drill time.
2. The file name `a08-b_upload_claim_data.png` says "claim"; the image shows
   `syntheticgeneral-policy-data.csv` being uploaded to `PolicyData/`. The DLQ message (a10) and the
   replayed execution (a16_a) are for the same policy file. The participant states this capture was
   taken during the drill; no time is visible in it.
3. `a17-b` shows the alarm list with state OK. The alarm's history panel is not captured.
4. Nothing unexpected was observed in the drill itself: the alarm reached ALARM, the email arrived,
   the replay reported 0 failures, and the replayed execution succeeded.
