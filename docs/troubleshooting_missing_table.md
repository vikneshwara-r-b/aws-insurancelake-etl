---
title: Troubleshooting a File with No Table
parent: User Documentation
nav_order: 9
---
# Troubleshooting: a File Landed but No Table Appeared
{: .no_toc }

This section shows how to find out what happened to a file uploaded to the Collect bucket when no
data appears in the Cleanse or Consume tables. Every run of the pipeline is identified by an
`execution_id`; the steps below find it, then use it in each place the pipeline records its work.

## Contents
{: .no_toc }

* TOC
{:toc}

## What You Need

* The S3 key of the file in the Collect bucket, in the form
  `<source_system>/<table>/[<year>/<month>/<day>/]<file name>`
* The approximate upload time, in UTC
* The environment; the names below use `dev`. Replace it with `test` or `prod` as needed.

## Where the Pipeline Records a File

| Place | What it holds | Key |
|---|---|---|
| Trigger Lambda `dev-insurancelake-etl-trigger`, log group `/aws/lambda/dev-insurancelake-etl-trigger` | Every S3 event the trigger received and why it stopped | File name, time |
| Dead-letter queue `dev-insurancelake-etl-trigger-dlq` | The raw S3 event, after the trigger failed and Lambda's two retries failed too | The S3 event |
| Job audit table `dev-insurancelake-etl-job-audit` | One item per run, written only after the workflow was started (or queued) | `execution_id` |
| State machine `dev-insurancelake-etl-state-machine` | One execution per run; the input contains the `execution_id` | Execution name |
| AWS Glue jobs `dev-insurancelake-collect-to-cleanse-job`, `dev-insurancelake-cleanse-to-consume-job`, `dev-insurancelake-consume-entity-match-job` | The transform; each run receives `--execution_id` | `execution_id` |
| Cleanse table `<source_system>.<table>` | The loaded rows, each with an `execution_id` column | `execution_id` |
| Consume table `<source_system>_consume.<table>` | Rows from the Consume SQL; has `execution_id` only if the SQL selects it | `execution_id` |
| Data quality results table `dev-insurancelake-etl-dq-results` | Results of each data quality rule | `execution_id` |
| Data lineage table `dev-insurancelake-etl-data-lineage` (when lineage is enabled) | Lineage operations | `step_function_execution_id` (the same value) |

The trigger creates a new `execution_id` for every invocation. If the trigger failed, no
`execution_id` exists for the file. A replay from the dead-letter queue creates a new `execution_id`,
but the execution name stays the same, because the name comes from the original S3 event.

How long the evidence is kept:
* Trigger Lambda logs: 30 days in Dev, 6 months in Test and Prod
* Dead-letter queue messages: 14 days
* Step Functions execution history: 90 days after the execution closes

## Step 1: Find the execution_id

Query the job audit table by source and upload time. `job_start_date_int` is the S3 event time in
seconds since the epoch.

```bash
aws dynamodb query \
    --table-name dev-insurancelake-etl-job-audit \
    --index-name source_key-job_start_date_int-index \
    --key-condition-expression "source_key = :source_key AND job_start_date_int >= :since" \
    --expression-attribute-values '{":source_key": {"S": "<source_system>/<table>"}, ":since": {"N": "<epoch seconds shortly before the upload>"}}'
```

The index returns `execution_id`, `job_start_date_int` and `job_latest_status`. Read the full item for
the run that matches your upload time:

```bash
aws dynamodb get-item \
    --table-name dev-insurancelake-etl-job-audit \
    --key '{"execution_id": {"S": "<execution_id>"}}'
```

The item holds `sfn_execution_name`, `sfn_input` (which includes `base_file_name`, to tell apart
several uploads to the same table), `job_latest_status`, `job_last_updated_timestamp` and, after a
failure, `error_message`.

* An item was found: go to Step 3.
* No item was found: go to Step 2.

## Step 2: No Audit Item

No audit item means the trigger did not start the workflow, or it started it but could not record
the run.

### 2a. Look for the execution by name

The execution name is the file name with every character other than letters, digits, `_` and `-`
removed, cut to 59 characters, then `-` and the S3 event time as `YYYYMMDDHHMMSSffffff` (UTC). For
example, `syntheticgeneral-policy-data.csv` uploaded at `2026-11-29T16:50:23.311Z` runs as
`syntheticgeneral-policy-datacsv-20261129165023311000`.

```bash
aws stepfunctions list-executions \
    --state-machine-arn <state machine ARN> \
    --query "executions[?starts_with(name, '<cleaned file name>-')]"
```

If an execution exists but no audit item does, the trigger started the workflow and then failed to
write the audit item (`record_etl_job_run() DynamoDB put_item failed` in the trigger log). Lambda's
retry found the execution already running and treated the event as a duplicate, so no audit item
was written. When the workflow ends, the status update creates an item with only the status fields,
which the `source_key` index cannot find. Take the `execution_id` from the execution input and go
to Step 3.

### 2b. Check the dead-letter queue

```bash
aws sqs get-queue-attributes \
    --queue-url "$(aws sqs get-queue-url --queue-name dev-insurancelake-etl-trigger-dlq --query QueueUrl --output text)" \
    --attribute-names ApproximateNumberOfMessages
```

A message in the queue means the trigger failed on every attempt. The alarm
`dev-insurancelake-etl-trigger-dlq-not-empty` is then in ALARM, and an alert email was sent if an alert
address is configured for the environment. Find
the cause in the trigger log (2c), fix it, then replay the event:

```bash
python3 hackathon/demo/replay_dlq.py \
    --queue-name dev-insurancelake-etl-trigger-dlq \
    --function-name dev-insurancelake-etl-trigger \
    --dry-run
# Then run the same command without --dry-run
```

The replay invokes the trigger with the original event and deletes each message only after the
trigger succeeds. Then return to Step 1.

### 2c. Read the trigger log

```bash
aws logs filter-log-events \
    --log-group-name /aws/lambda/dev-insurancelake-etl-trigger \
    --start-time <epoch milliseconds shortly before the upload> \
    --filter-pattern '"<file name>"'
```

| Log message | Meaning | What to do |
|---|---|---|
| `File object ... cannot be processed without 2 levels of directory structure` | The key has fewer than two folders. The trigger returns normally: no retry, no dead-letter queue entry, no alarm | Upload the file again under `<source_system>/<table>/` |
| `Ignoring folder creation: ...` | The key is a folder, not a file | Nothing to process |
| `RuntimeError: Step Function StartExecution failed: ...` | The workflow could not be started. Lambda retries, then sends the event to the dead-letter queue | Fix the cause, then replay (2b) |
| `RuntimeError: record_etl_job_run() DynamoDB put_item failed: ...` | The workflow started, but the audit item was not written | See 2a |
| `Duplicate event for ...; execution ... already started, nothing to do` | S3 delivered the same event again; the first delivery started the workflow | Look for the execution by name (2a) |
| `Dependent workflow JSON ... found; queuing job execution` | The run waits for a dependency (`job_latest_status` is `QUEUED`) | See Step 3 |
| No log entry for the file | The trigger was not invoked | Check the file is in the Collect bucket of the right environment and account |

## Step 3: Follow the execution_id by Status

### QUEUED

The run waits for a dependent workflow, as configured in
`etl/transformation-spec/<source_system>-<table>-dependent.json`. The dependency trigger Lambda,
invoked by the ETL notification topic, starts it later and sets the status to `STARTED`. This path
has no dead-letter queue or alarm.

### STARTED

The workflow was started. Open the execution:

```bash
aws stepfunctions describe-execution \
    --execution-arn arn:aws:states:<region>:<account-id>:execution:dev-insurancelake-etl-state-machine:<sfn_execution_name>
```

* `RUNNING`: wait; the AWS Glue tasks retry some service errors before failing.
* `FAILED` while the audit item still says `STARTED`: the failure path did not complete. Read the
  execution history in the Step Functions console.

### FAILED

`error_message` in the audit item holds the error from the AWS Glue task. The execution also failed,
so the alarm `dev-insurancelake-etl-state-machine-failed` is in ALARM. If an alert address is configured
for the environment, it received the alarm email and the `FAILED` message from the ETL notification
topic.

1. Open the execution in the Step Functions console and select the failed AWS Glue task to see the
   job run.
1. Read the job run's logs in CloudWatch.
1. If the error is `Data quality check failed`, a halt rule failed. Read the rule results:

    ```bash
    aws dynamodb query \
        --table-name dev-insurancelake-etl-dq-results \
        --key-condition-expression "execution_id = :id" \
        --expression-attribute-values '{":id": {"S": "<execution_id>"}}'
    ```

    Rows that failed quarantine rules are in `<source_system>.<table>_quarantine_<ruleset>`. See
    [Data Quality](data_quality.md).
1. Fix the data or the configuration, then upload the file again.

### SUCCEEDED

The workflow finished. Check the rows from this run in Amazon Athena (workgroup `insurancelake`):

```sql
SELECT COUNT(*) FROM <source_system>.<table> WHERE execution_id = '<execution_id>';
```

Athena shows database and table names in lower case. The Consume table is
`<source_system>_consume.<table>`; filter it by `execution_id` only if its Consume SQL selects that
column. If the table exists but the rows are not where you expect them, check the partition: the
`year`, `month` and `day` come from the S3 event time unless the key overrides them (see
[Override Partition Values](loading_data.md#override-partition-values)).

## Known Gaps

* A file at the wrong folder depth is ignored with a log message only (Step 2c). No alarm fires.
* The dependency trigger Lambda, invoked by the ETL notification topic, has no dead-letter queue or alarm.
* If the audit item cannot be written after the workflow starts, the run can be found only by
  execution name (Step 2a).
