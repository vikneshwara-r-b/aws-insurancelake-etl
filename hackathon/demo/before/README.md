# "Before" evidence

These are captures of the unmodified baseline deployment (single account, us-east-2, Dev), taken
before any code change. Account identifiers are masked.

Console times are shown in UTC+05:30 unless the capture says UTC.

## healthy-baseline/: a normal run end to end

| File | What it shows | Finding it supports |
|------|---------------|---------------------|
| `01_cdk_list_of_both_projects.png` | `cdk list` output for both projects (ETL and infrastructure) | context |
| `02_cf_all_stacks_list.png` | CloudFormation Stacks (8), all CREATE_COMPLETE: six Dev ETL stacks, the Dev S3 bucket zones stack and CDKToolkit | context |
| `03_load_dynamodb_data.png` | CloudShell (us-east-2) command that loads lookup data into `dev-insurancelake-etl-value-lookup` | context |
| `04_dynamodb_dev-insurancelake-etl-value-lookup.png` | `dev-insurancelake-etl-value-lookup` scan: 2 items (`LOB`, `StateCd`) for `SyntheticGeneralData` | context |
| `05_aws_s3_cp.png` | CloudShell `aws s3 cp` of `syntheticgeneral-claim-data.csv` to the Collect bucket, `SyntheticGeneralData/ClaimData/` | context |
| `06_collect_bucket_SyntheticGeneralData_file.png` | Collect bucket `ClaimData/` holds `syntheticgeneral-claim-data.csv` (306.5 KB) | context |
| `07_lambda_s3_event_notification.png` | `dev-insurancelake-etl-trigger` has one trigger: S3 `s3:ObjectCreated:*` on the Collect bucket | F3 (the trigger path) |
| `08_lambda_no_dlq.png` | `dev-insurancelake-etl-trigger` asynchronous invocation: maximum event age 6 hours, 2 retry attempts, dead-letter queue service None | F3 (flagged state) |
| `09_dev-insurancelake-etl-job-audit_table.png` | `dev-insurancelake-etl-job-audit` scan: 1 item, execution_id `99dc7283-…`, status SUCCEEDED | context |
| `11_dev-insurancelake-etl-state-machine_success_state.png` | Step Functions execution graph for the claim file: success path completed | context |
| `12_cloudwatch_no_alarm.png` | CloudWatch Alarms (0): "No alarms" | F4 |
| `13_claimdata_athena_results.png` | Athena (workgroup `insurancelake`) `select * from syntheticgeneraldata.claimdata limit 100`: 100 rows, execution_id matches 09 | context |

There is no capture numbered 10.

## silent-failure/: the trigger fails and the file is lost without notice

| File | What it shows | Finding it supports |
|------|---------------|---------------------|
| `b01_lambda_env_vars_before_editing.png` | `dev-insurancelake-etl-trigger` environment variables before the drill: `SFN_STATE_MACHINE_ARN` is the state machine ARN | drill setup |
| `b02_lambda_env_var_added_bogus_value.png` | `SFN_STATE_MACHINE_ARN` changed to `does-not-exist` | drill setup |
| `b03_cloudshell_aws_s3_cp.png` | CloudShell `aws s3 cp` of `syntheticgeneral-policy-data.csv` to the Collect bucket, `SyntheticGeneralData/PolicyData/` | drill |
| `b04_cloudwatch_logs.png` | Log group `/aws/lambda/dev-insurancelake-etl-trigger`, filtered on `RuntimeError`: 3 events (06:54:02, 06:55:00, 06:57:09 UTC), each "Step Function StartExecution failed … (InvalidArn) … does-not-exist" | F3 |
| `b05_dev-insurancelake-etl-state-machine_executions.png` | `dev-insurancelake-etl-state-machine` Executions: only the earlier claim run (started 11:24:19), no execution for the policy file | F3 |
| `b06_dev-insurancelake-etl-job-audit_job_scan.png` | `dev-insurancelake-etl-job-audit` scan at 12:58:50: still 1 item, the earlier SUCCEEDED run | F3 |
| `b07_cloudwatch_alarm_after_failure.png` | CloudWatch Alarms (0): "No alarms". The region and time are not visible in the capture | F4 |
| `b08_dev-insurancelake-etl-notification-topic_subscriptions.png` | `dev-insurancelake-etl-notification-topic`: 1 subscription, protocol LAMBDA; no human subscriber | F4 |
| `b09_collect_bucket_policy_data.png` | Collect bucket `PolicyData/` holds `syntheticgeneral-policy-data.csv` (10.0 MB) | F3 (file landed, no table) |
| `b10_a_lambda_error_graph.png` | `dev-insurancelake-etl-trigger` monitoring: invocations sum 4, errors max 1, success rate min 0% | F3, F4 |
| `b10_b_lambda_async_events.png` | Async events: Received sum 2, Dropped sum 1; Async delivery failures: no data | F3 (event dropped) |
| `b11_restored_state_machine_arn.png` | `dev-insurancelake-etl-trigger` environment variables, last fetched 16:20:05: `SFN_STATE_MACHINE_ARN` restored to the state machine ARN | drill cleanup |

Findings F3 and F4 are described in
[../../review-baseline/aws-well-architected-review-report.md](../../review-baseline/aws-well-architected-review-report.md).
