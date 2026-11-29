# 0001: No Silent Failures in the ETL Trigger

## Context

Amazon S3 invokes the `etl-trigger` Lambda function asynchronously for every object created in the
Collect bucket. When the function fails, Lambda retries it twice and then discards the event. Before
this change the function had no dead-letter queue, no on-failure destination and no alarm, so the
file stayed in the Collect bucket unprocessed and nobody was told. This is finding F3 (High), best
practice REL05-BP04, in the baseline review in [hackathon/review-baseline/](../../hackathon/review-baseline/).

The implementation is in `lib/failure_alerting.py`, `lib/step_functions_stack.py`,
`lib/state_machine_trigger/lambda_handler.py` and `hackathon/demo/replay_dlq.py`, with tests in
`test/test_failure_alerting.py`, `test/test_step_functions_stack.py`,
`test/test_state_machine_trigger.py` and `test/test_replay_dlq.py`.

## Decisions

**1. An SQS dead-letter queue on the trigger function.** Lambda writes the failed event to the queue
unchanged and adds the error in message attributes, so the message body is the original S3 event.
*Alternative: an on-failure destination.* Its record wraps the event in an invocation record
(`requestPayload`, `responsePayload` and so on), which would have to be unwrapped before the trigger
could process it again. The dead-letter queue body can be passed back to the trigger as it is.

**2. Replay is a script a person runs, not automatic.** `hackathon/demo/replay_dlq.py` invokes the
trigger synchronously with each message body and deletes a message only after the invocation returns
without an error; on an invoke error or a function error the message stays in the queue. It has a
`--dry-run` mode. *Alternative: automatic replay.* SQS dead-letter queue redrive moves messages only to
SQS queues, not to a Lambda function, and an automatic replay of a persistent fault (for example a
wrong configuration value) would fail in a loop. A person fixes the cause first, then replays.

**3. A duplicate S3 event is treated as already started, only when it is one.** S3 can deliver the
same event more than once. The execution name comes from the file name and the event time, so a
second delivery gets `ExecutionAlreadyExists`, which used to be a failure. Once failures alarm, that
would raise false alarms. The handler now calls DescribeExecution and returns success without a new
audit item only if the existing execution has the same bucket, folder and file name. A different
object with the same name and time, any other `ClientError`, and a failure of the check itself all
raise, so Lambda retries and the dead-letter queue catches the event.
*Alternative: ignore every `ExecutionAlreadyExists`.* That would hide a real collision.

**4. A separate KMS key and a separate alert topic.** CloudWatch alarms can publish to an encrypted SNS
topic only if the key policy allows `cloudwatch.amazonaws.com`. The new key encrypts the dead-letter
queue and the new alert topic. Its CloudWatch statement is limited with `aws:SourceAccount` and
`aws:SourceArn` (alarms in this account and Region); the alert topic's CloudWatch publish statement is
limited with `aws:SourceAccount`. Both the queue and the topic deny requests without TLS.
*Alternative: reuse the shared data lake key and the existing ETL notification topic.* That key is
defined in the Infrastructure repository (`lib/s3_bucket_zones_stack.py`) and grants service access
only to SNS and CloudWatch Logs; widening it would affect every bucket it encrypts.

**5. The alert email address comes from an SSM parameter.** `lib/configuration.py` holds only the
parameter name per environment (Dev: `/insurancelake/dev/etl/failure-alert-email`; Test and Prod:
empty, so no subscription). CloudFormation resolves the value at deploy time, so the repository and the
template never hold an address, and a manual deploy and the pipeline (which runs a plain `cdk synth`)
use the same value. *Alternative: CDK context or a value in the code.* Context does not reach the
pipeline's synth, and a value in the code would put an address in the repository.

**6. Alarm design.**
* `etl-trigger-dlq-not-empty`: maximum of `ApproximateNumberOfMessagesVisible` above 0 in one
  1-minute period; missing data is not breaching, so an empty or idle queue stays OK.
* `etl-trigger-errors`: sum of Lambda `Errors` at least 1 in any 1-minute period of a 5-period window.
  Each retry is a separate invocation, and the window keeps the alarm in ALARM between retries of the
  same event, so one incident sends one notification.
* Alarms notify the alert topic on ALARM only; there are no OK actions.
*Alternative: a 1-period errors alarm.* It could return to OK between retries and notify again.

## Known Limits

* A file with fewer than two folders in its key gets a normal 400 response, so it is not retried and
  never reaches the dead-letter queue. See [Troubleshooting Missing Data](../troubleshooting_missing_table.md).
* The dependency trigger Lambda, invoked by the ETL notification topic, has no dead-letter queue or alarm.
* If StartExecution succeeds but the audit write fails, the retry finds the execution and counts the
  event as a duplicate, so no audit item is written for that run.
* Test and Prod have no alert recipient by default; the alarms fire, but no email is sent.
* The dead-letter queue keeps messages for 14 days; replay them before then.

## Evidence

Evidence for the dead-letter queue path: [hackathon/demo/after/](../../hackathon/demo/after/).
