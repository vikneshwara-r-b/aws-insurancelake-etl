# F4 evidence: FAILED email and state-machine-failed alarm (bad-file drill)

Captures of the Dev deployment (single account, us-east-2) after the F4 change was deployed, and of a
drill that uploaded a file with failing data quality. Account identifiers, the bucket account segment,
the topic owner, the subscription endpoint and the console identity menu are masked.

Drill method: `resources/syntheticgeneral-policy-data-bad.csv` was uploaded to the Collect bucket under
`SyntheticGeneralData/PolicyData/`. No configuration was changed for this drill.

## Index

| File | What it shows | What it proves |
|------|---------------|----------------|
| `p01_cfn_stepfunctions_update_complete.png` | CloudFormation: stack `Dev-InsuranceLakeEtlStepFunctions` in `UPDATE_COMPLETE`. The "Created time" column reads 2026-11-29 09:33:23 UTC+0530; the update time is not shown | The stack is in a completed state. It does not show when the last update ran; see p02 to p04 and d04-b for the deployed F4 resources |
| `p02-a_sns_notification_topic_subscriptions.png` | SNS topic `dev-insurancelake-etl-notification-topic` ("InsuranceLake ETL Notifications Topic", Standard): Subscriptions (2), `243a22b5-…` EMAIL Confirmed (endpoint masked) and `b25951ac-…` LAMBDA Confirmed | F4: the existing ETL notification topic now has a confirmed email subscriber besides the Lambda (compare `../before/silent-failure/b08_dev-insurancelake-etl-notification-topic_subscriptions.png`: 1 subscription, LAMBDA) |
| `p02-b_sns_email_subscription_filter_failed.png` | Subscription `243a22b5-…`, protocol EMAIL, status Confirmed, filter policy scope "Message attributes", filter policy `{"status": ["FAILED"]}` | F4: the email subscription receives only messages whose `status` attribute is FAILED |
| `p03_sns_notification_topic_access_policy_tls_deny.png` | Access policy of `dev-insurancelake-etl-notification-topic`: one statement, Sid `AllowPublishThroughSSLOnly`, Effect Deny, Principal `*`, Action `sns:Publish`, Condition `aws:SecureTransport` = `false` | The ETL notification topic denies publishing without TLS |
| `p04_cloudwatch_three_alarms_ok_before_drill.png` | CloudWatch Alarms (3), all OK, actions enabled. Last state update (UTC): `etl-trigger-errors` 2026-11-30 03:41:12 (Errors >= 1 for 1 datapoints within 5 minutes); `etl-state-machine-failed` 2026-11-30 03:39:57 (ExecutionsFailed >= 1 for 1 datapoints within 1 minute); `etl-trigger-dlq-not-empty` 2026-11-29 17:25:27 | F4: the two new alarms exist. All three were OK, with last state updates before the drill's S3 event time (04:05:11 UTC, d01) |
| `p05_upload_bad_policy_data.png` | CloudShell (us-east-2): `aws s3 cp resources/syntheticgeneral-policy-data-bad.csv` to the Collect bucket under `SyntheticGeneralData/PolicyData/`, and the `upload:` confirmation | Drill trigger. No time is visible |
| `d01_sfn_execution_failed_graph.png` | Execution `syntheticgeneral-policy-data-badcsv-20261130040511139000` of `dev-insurancelake-etl-state-machine`: "Error in step: DevInsuranceLakeEtlFailedState", cause "End of failure path, root cause from Glue task step". Graph: Collect Glue job "Caught error"; failure job audit Lambda and failure SNS publish succeeded; Fail state failed; the Cleanse job, entity match and success branch did not run | The trigger started the workflow; the Collect job failure was caught and routed to the failure path, which ended in the Fail state |
| `d02_dynamodb_job_audit_error_message.png` | `dev-insurancelake-etl-job-audit` scan (started November 30, 2026, 09:42:57), 3 items. Item `2261281f-bdce-4724-a6e0-41520cf98bd4`: error_message "Error Category: UNCLASSIFIED_ERROR; Failed Line Number: 357; RuntimeError: Data quality check failed", job_last_updated_timestamp 2026-11-30 04:09:17.856218. The other two items are from 29 Nov. The `job_latest_status` column is not visible | The run was audited with the Glue error. The FAILED status is shown in d03, not here |
| `d03_job_failed_email.png` | Email "Job Failed" from "InsuranceLake ETL Notifications Topic" (the SNS no-reply sender), received 9:39 AM. Body: the execution input (`execution_id` `2261281f-…`, `base_file_name` `syntheticgeneral-policy-data-bad.csv`), the Glue task result (`JobName` `dev-insurancelake-collect-to-cleanse-job`, `JobRunState` FAILED, `ErrorMessage` "… RuntimeError: Data quality check failed", `StartedOn` 1796011514773, `CompletedOn` 1796011730638, `ExecutionTime` 207) and the status update result "DynamoDB status updated with status FAILED …" with response `Date` Mon, 30 Nov 2026 04:09:18 GMT. Unsubscribe link for subscription `…:243a22b5-…` on `dev-insurancelake-etl-notification-topic` | F4: a failed pipeline run reached a person by email through the filtered subscription, with the error and the `execution_id` |
| `d04-a_alarm_state_machine_failed_in_alarm.png` | Alarm `dev-insurancelake-etl-state-machine-failed` (current state OK): ExecutionsFailed graph with one datapoint at 1, and the state bar tooltip "Status Changed: In alarm, Start: 2026-11-30 04:10:57 (UTC), End: 2026-11-30 04:16:57 (UTC)" | F4: the state machine failure (a Glue job failure, per d01) raised the alarm. The History tab is not captured |
| `d04-b_alarm_state_machine_failed_email.png` | Email `ALARM: "dev-insurancelake-etl-state-machine-failed" in US East (Ohio)` from "InsuranceLake ETL Failure Alerts", received 9:40 AM. State change OK -> ALARM, datapoint [1.0 (30/11/26 04:09:00)], timestamp Monday 30 November, 2026 04:10:57 UTC, `AWS/States` `ExecutionsFailed`, period 60 s, Sum, notBreaching. The description ends with "Playbook: docs/troubleshooting_missing_table.md in the repository." | F4: the alarm reached a person by email, with a pointer to the failure playbook |
| `d05-a_alarms_ok_after_drill.png` | CloudWatch Alarms (3), all OK. Last state update (UTC): `etl-state-machine-failed` 2026-11-30 04:16:57; `etl-trigger-errors` 2026-11-30 03:41:12; `etl-trigger-dlq-not-empty` 2026-11-29 17:25:27 | The state-machine alarm returned to OK. The trigger-errors and DLQ alarms did not change state during the drill (same last update as p04) |
| `d05-b_sqs_dlq_empty.png` | `dev-insurancelake-etl-trigger-dlq`, "Send and receive messages": polling Success, 0 receives/second, messages available 0, Messages (0) | The trigger did not fail: nothing was dead-lettered. No time is visible |

## Timeline

Only times that can be read in the images. Times are as displayed unless marked as converted.

| Event | Time | Time zone | Source |
|-------|------|-----------|--------|
| Alarms OK before the drill (last state updates) | 2026-11-30 03:39:57 and 03:41:12 | UTC | p04 |
| File uploaded | not shown | not shown | p05 |
| S3 event time | 2026-11-30 04:05:11.139 | UTC (the execution name ends with the S3 event time) | d01 |
| Execution started | not shown | not shown | — |
| Collect Glue job started | 04:05:14.773 | UTC, converted from `StartedOn` 1796011514773 (epoch ms) | d03 |
| Collect Glue job ended (FAILED) | 04:08:50.638 | UTC, converted from `CompletedOn` 1796011730638 (epoch ms) | d03 |
| ExecutionsFailed datapoint (1-minute period) | 30/11/26 04:09:00 | UTC | d04-b |
| Job audit item updated | 2026-11-30 04:09:17.856218 | not shown | d02 |
| Status update response | Mon, 30 Nov 2026 04:09:18 | GMT | d03 |
| Execution failed (end time) | not shown | not shown | — |
| FAILED email received | 9:39 AM | not shown | d03 |
| Alarm OK -> ALARM | 2026-11-30 04:10:57 | UTC | d04-a, d04-b |
| Alarm email received | 9:40 AM | not shown | d04-b |
| Alarm ALARM -> OK | 2026-11-30 04:16:57 | UTC | d04-a, d05-a |
| DLQ empty | not shown | not shown | d05-b |

Durations (both end points in UTC):
- S3 event time to Collect job start: 04:05:11.139 to 04:05:14.773 = 3.634 s.
- Collect job run: 04:05:14.773 to 04:08:50.638 = 3 min 35.865 s (`ExecutionTime` 207 in d03).
- S3 event time to alarm: 04:05:11.139 (d01) to 04:10:57 (d04-b) = 5 min 45.861 s.
- Alarm in ALARM: 04:10:57 to 04:16:57 (d04-a) = 6 min 0 s.

Time zone note: the images mix UTC (CloudWatch, the S3 event time in the execution name, the alarm
email body, the Glue epoch values) and UTC+05:30 (the CloudFormation created time in p01). The email
client shows 9:39 AM and 9:40 AM, and the DynamoDB console shows a scan time and
`job_last_updated_timestamp`, all without a time zone; they are not used for any duration.

## Notes

1. The images do not show which data quality rule failed; the error is "Data quality check failed"
   (d02, d03).
2. No image shows whether a success email arrived, or the contents of the Cleanse or Consume tables.
   d01 shows that the Cleanse job did not run in this execution.
3. The `etl-state-machine-failed` alarm is 1 of 1 over 1 minute with missing data not breaching, so it
   returned to OK on its own (d04-a, d05-a). No OK email is sent by design.
