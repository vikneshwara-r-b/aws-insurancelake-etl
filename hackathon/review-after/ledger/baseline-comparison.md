# Baseline comparison — run 20261129T190508Z-r2x7

The user supplied the earlier review in `aws-insurancelake-etl/hackathon/review-baseline/` (run 20261128T181248Z-q7m2, ETL commit 179c6c7) for comparison. It is a document the user supplied, not evidence for this run: no row, status or quote below was copied into this run's ledger. This run reviewed ETL commit 08189ae875fe61fd6d7a994289b9ac3ed612ab79; the Infrastructure repository (ca036b7) is unchanged. Path shorthand: `ETL/` = aws-insurancelake-etl, `INF/` = aws-insurancelake-infrastructure.

## 1. What changed in the code between the two reviews

Only these source files changed (179c6c7 to 08189ae): `ETL/lib/failure_alerting.py` (new), `ETL/lib/step_functions_stack.py`, `ETL/lib/state_machine_trigger/lambda_handler.py`, `ETL/lib/configuration.py`, `ETL/lib/tagging.py`, `ETL/requirements.txt`, plus `ETL/hackathon/demo/replay_dlq.py`, `ETL/docs/troubleshooting_missing_table.md` (new) and tests. Every other file, and all of INF, is byte-for-byte the code the baseline reviewed. So any status change on a BP whose evidence lies only in unchanged files is a difference in reviewer judgement, not a change in the workload.

## 2. Baseline findings: resolved, partly resolved or still open

| Baseline | Severity then | Verdict now | Evidence in the code at 08189ae | This run |
|---|---|---|---|---|
| F1 IAM user for git mirror | High | Still open | `INF/lib/code_commit_stack.py:63-86`, `ETL/lib/code_commit_stack.py:59`, mirror on by default `INF/lib/configuration.py:97` | F1, High |
| F2 Admin pipeline, no approval | High | Still open | `INF/lib/prerequisites/bootstrap_target_account.sh:9-11`; synth runs only `cdk synth`, no approval `ETL/lib/pipeline_stack.py:105-122` | F2, High |
| F3 Trigger Lambda has no DLQ or alarm | High | **Resolved** | SSE-KMS DLQ with SSL and 14-day retention `ETL/lib/failure_alerting.py:86-95`, own rotating CMK `:63-84`; attached `ETL/lib/step_functions_stack.py:276,620`; DLQ-depth alarm to an owned, encrypted, TLS-only topic `failure_alerting.py:97-134`; replay that deletes only after success `ETL/hackathon/demo/replay_dlq.py:85-104`; duplicate S3 events treated as success only when the existing execution is for the same object `ETL/lib/state_machine_trigger/lambda_handler.py:85-130,268-288`; live drill `ETL/hackathon/demo/after/README.md:16-33,41-65`. REL05-BP04 moved from Partially Implemented / **High** to Partially Implemented / **Medium**; what remains is missing timeouts (F12). | none (residual in F12) |
| F4 No alarms; failures reach no one | Medium | **Partly resolved** | Added: state-machine ExecutionsFailed alarm `step_functions_stack.py:281-289`, trigger Errors alarm `:292-301`, DLQ alarm, FAILED-only email on the notification topic `:362-368`, address from SSM `ETL/lib/configuration.py:125`. Still missing: Test and Prod have no recipient (`configuration.py:136,146` are `''`), no TimedOut/Aborted alarm, no alarm on the dependency or status Lambdas, no dashboard, no escalation path. SEC04-BP02 moved from Not Implemented to Partially Implemented; REL06-BP03, REL11-BP01, REL11-BP06 and OPS06-BP01 stay Partially Implemented / Medium. The SFN-failed alarm and FAILED email are committed but not yet drilled (`ETL/HACKATHON.md:28-31` unticked). | F4, Medium |
| F5 Tests not in pipeline | Medium | Still open | `ETL/lib/pipeline_stack.py:111-119` runs pip install and `cdk synth` only | F5, Medium |
| F6 Unpinned dependencies | Medium | Still open (re-rated High) | `ETL/requirements.txt` now pins `aws-cdk-lib<2.276.0` and `cdk-nag>=2,<3`, but boto3, rapidfuzz and recordlinkage stay unpinned; Glue installs PyPI modules at run time `ETL/lib/glue_jobs_stack.py:174,259`; `npm install -g aws-cdk` `pipeline_stack.py:115`. SEC11-BP06 is now Not Implemented / High (baseline Not Implemented / Medium): same code, different Impact rating. | F6, High |
| F7 Broad consumer access, one Glue role | Medium | Still open | `ETL/lib/data_lake_consumer_stack.py:79-175`; `ETL/lib/glue_jobs_stack.py:93-108` | F7, Medium |
| F8 KMS key policy without conditions | Medium | Still open (the new FailureAlerting key does use `aws:SourceAccount` and `aws:SourceArn`, `failure_alerting.py:72-84`) | `INF/lib/s3_bucket_zones_stack.py:175-201` | F8, Medium |
| F9 Unsalted PII hashing | Medium | Still open (re-rated High) | `ETL/lib/glue_scripts/lib/datatransform_dataprotection.py:30`; token table on the shared CMK `ETL/lib/dynamodb_stack.py:84-85`. This run's SEC07-BP02 row rates the missing sensitivity mapping and key/account isolation High. | F9, High |
| F10 Non-atomic overwrite; audit after start | Medium | **Partly resolved** | Duplicate S3 deliveries are now idempotent (`lambda_handler.py:85-130,268-288`). Still open: purge-then-append `ETL/lib/glue_scripts/etl_collect_to_cleanse.py:335-350`; audit item written after StartExecution `lambda_handler.py:262,311`; execution name is file name plus timestamp `:240`. | F10, Medium |
| F11 No burst buffer | Medium | Still open | `ETL/lib/glue_jobs_stack.py:187,228,269` max_concurrent_runs 10; no queue or concurrency limit on the trigger | F11, Medium |
| F12 No Glue/SFN timeouts | Medium | Still open (not attempted) | `ETL/lib/glue_jobs_stack.py:157-278`; `ETL/lib/step_functions_stack.py:207-217,395-438` | F12, Medium |
| F13 All environments in one account | Medium | Still open | `ETL/lib/configuration.py:86,119,131,141`; `INF/lib/configuration.py:78-128` | F13, Medium |
| F14 Glue Data Catalog encryption off | Low | Still open | `ETL/lib/glue_jobs_stack.py:280-297` commented out | merged into F9 |
| F15 No continuous config/access analysis | Low | Still open | no AWS Config, Access Analyzer or GuardDuty in ETL or INF IaC | F15, Medium |
| F16 Metrics, tracing, log analysis gaps | Low | Still open | Lambda helper sets no active tracing `step_functions_stack.py:553-628`; no dashboard or KPI metric in ETL/lib | F16, Medium |
| F17 Raw data kept indefinitely | Low | Still open | `INF/lib/s3_bucket_zones_stack.py:228-246` noncurrent-version expiry only | F17, Low |
| F18 No owner or expiry tags | Low | **Partly resolved** | ETL stacks now get `<prefix>:owner` and `<prefix>:expires-on` (`ETL/lib/tagging.py:14-26,42-53,98-105`; `ETL/lib/configuration.py:115-116,126-128,137-138,147-148`). INF stacks are not tagged and nothing acts on expires-on, so COST03-BP01 stays Partially Implemented / Low. Not yet deployed per `ETL/HACKATHON.md:30`. | F18, Low |
| F19 No failure playbook | Low | **Partly resolved** | New playbook keyed by execution_id `ETL/docs/troubleshooting_missing_table.md:1-203`, linked from `ETL/README.md`. Still missing: escalation and owner, alarm descriptions do not link it (`failure_alerting.py:120-123`), replay is manual. This run rated OPS05-BP01, OPS05-BP02 and REL12-BP01 Partially Implemented / **Medium** (baseline: Low). | F19, Medium |
| F20 RPO, DR runbook, isolated backups undefined | Low | Still open (re-rated High) | `ETL/docs/well_architected.md:103` leaves RPO/RTO to administrators; no Object Lock, AWS Backup vault or cross-account copy. REL09-BP05 is now Not Implemented / High (baseline Partially Implemented / Low): same code, stricter rating. | F20, High |
| F21 Glue scripts overwritten in place | Low | Still open | REL08-BP04 Partially Implemented / Low | F21, Low |
| F22 Cost model gaps, Glue Flex unused | Low | Still open | no budget or anomaly monitor in IaC; no `execution_class` on Glue jobs | F22 Medium, F31 Low |
| F23 Shared SG, open egress | Low | Still open | `INF/lib/vpc_stack.py:87-98` | F23, Medium |
| F24 No quota inventory | Low | Still open | no Service Quotas or Quota Monitor in IaC or docs | F24, Medium |
| F25 No secure-coding guide or ADRs | Low | Still open | no written guideline in ETL/docs or CONTRIBUTING.md | F25 Medium, F34 Low |
| F26 Human principals not inventoried | Low | Still open | SEC02-BP01 Partially Implemented / Medium | merged into F7 |
| F27 Runtime currency; entity match on Glue 4.0 | Low | Still open | `ETL/lib/glue_jobs_stack.py:271` | F27, Low |

Summary: 1 resolved (F3), 4 partly resolved (F4, F10, F18, F19), 22 still open. Of the 22 still open, F12 was in the hackathon scope as "only if time allows" and was not attempted; the rest were out of scope.

## 3. New findings in this run

| ID | Severity | What | Caused by the hackathon change? |
|---|---|---|---|
| F28 | Medium | Resilience testing is one hand-run drill, not code and not scheduled (REL12-BP04, REL08-BP03) | No. The drill is new evidence; the gap is that it is not repeatable |
| F29 | Medium | Excel workbook passwords can sit in spec config files; no secret scanning (SEC02-BP03) | No (pre-existing code, `ETL/lib/glue_scripts/etl_collect_to_cleanse.py:158-159`) |
| F31 | Low | Cost review, data-transfer model and pricing-model details | No |
| F32 | Low | `etl-notification-topic` has no `enforce_ssl` (`ETL/lib/step_functions_stack.py:89-95`) | Pre-existing topic, but the hackathon added a human email subscriber to it (`:362-368`), so it now carries alerts to people. Small, one-line fix |
| F33 | Low | No sustainability KPI, dashboard or Region criterion (SUS01) | No |
| F34 | Low | Sizing and trade-off choices not backed by measurements | No |
| F35 | Low | No error classification, emergency levers or scheduled game days | No |
| F36 | Low | No metric/trace review cadence; review and Dev deploys not enforced | No |

## 4. Did the hackathon make anything worse?

Nothing material. Items to state honestly:
- `ETL/requirements.txt` caps `aws-cdk-lib<2.276.0` (to keep cdk-nag from flagging the Python 3.14 runtime). It is a deliberate pin, but it will hold CDK back until removed (F27, PERF05-BP04).
- Alerts reach a person only in Dev. Test and Prod default to no subscriber (`ETL/lib/configuration.py:136,146`), so alarms fire into an empty topic there. That is an improvement over no alarms, but not "failures reach a person" outside Dev.
- The FAILED email was added to an existing topic that does not enforce TLS (F32).
- The trigger role gained `states:DescribeExecution` on this state machine's executions (`ETL/lib/step_functions_stack.py:303-322`); it is scoped and its cdk-nag suppression carries a reason.

## 5. Status distribution, and why the totals are not like-for-like

| Pillar | Baseline I / PI / NI / NA / CD | This run I / PI / NI / NA / CD |
|---|---|---|
| Reliability (63) | 16 / 24 / 0 / 8 / 15 | 6 / 37 / 8 / 8 / 4 |
| Operational excellence (28) | 5 / 11 / 1 / 1 / 10 | 0 / 23 / 2 / 1 / 2 |
| Security (52) | 12 / 20 / 3 / 3 / 14 | 3 / 35 / 2 / 1 / 11 |
| Performance efficiency (26) | 7 / 6 / 1 / 8 / 4 | 5 / 10 / 2 / 6 / 3 |
| Cost optimization (33) | 13 / 6 / 0 / 2 / 12 | 7 / 18 / 0 / 1 / 7 |
| Sustainability (14) | 8 / 2 / 0 / 1 / 3 | 7 / 3 / 3 / 1 / 0 |
| Cloud Foundations (45) | 0 / 0 / 0 / 0 / 45 | 0 / 0 / 0 / 0 / 45 |
| **Total (261)** | 61 / 69 / 5 / 23 / 103 | 28 / 126 / 17 / 18 / 72 |

This run judged each shard with an independent reader subagent, against framework pages that have the same lengths as the baseline's where checked (for example SUS04-BP01, 4473 characters in both runs). Those readers were markedly stricter: many BPs whose code did not change moved from Implemented or Cannot Determine to Partially Implemented, and Operational excellence has no Implemented BP at all. Because of that, the drop in Implemented count and the higher count of gap rows **do not mean the workload regressed**: section 1 shows the only code changes, and every one of them was an addition (DLQ, alarms, idempotency, tags, playbook). The fair comparison is the BPs the hackathon targeted:

| Finding | BP | Baseline | This run | Reading |
|---|---|---|---|---|
| F3 | REL05-BP04 | Partially Implemented / High | Partially Implemented / Medium | Improved; the only High reliability gap from the baseline is gone |
| F4 | SEC04-BP02 | Not Implemented / Medium | Partially Implemented / Medium | Improved |
| F4 | REL06-BP03, REL11-BP01, REL11-BP06, OPS06-BP01 | Partially Implemented / Medium | Partially Implemented / Medium | Same status; reasons now cite remaining gaps (Test/Prod recipient, TimedOut alarm, dependency Lambda) instead of "no alarms" |
| F12 | REL05-BP05 | Partially Implemented / Medium | Partially Implemented / Medium | Unchanged (not attempted) |
| F18 | COST03-BP01 | Partially Implemented / Low | Partially Implemented / Low | Tags added; status held because INF is untagged and expiry is not enforced |
| F19 | OPS05-BP01, OPS05-BP02, REL12-BP01 | Partially Implemented / Low | Partially Implemented / Medium | Playbook added, but this run rated the remaining gaps (escalation, alarm links) higher |

Highest severity: the baseline had 3 High findings (F1, F2, F3) and this run has 5 (F1, F2, F6, F9, F20). F3 left the High list because of the change; F6, F9 and F20 entered it because this run rated unchanged code more severely (SEC11-BP06, SEC07-BP02, REL09-BP05).
