State as of commit 08189ae, before the 30 Nov deployment and the F4 drill. Prepared with Claude Code from the two runs; verdicts in Step 2 are the preparer's own (F10 differs from the reviewer's wording). Later commits (F32 TLS fix and any others after 08189ae) are not covered by the review.

# Baseline vs second Well-Architected review: evidence-backed comparison

- Baseline: run `20261128T181248Z-q7m2`, ETL code at `179c6c7`, files in `aws-insurancelake-etl/hackathon/review-baseline/`.
- New: run `20261129T190508Z-r2x7`, ETL code at `08189ae875fe61fd6d7a994289b9ac3ed612ab79`, files in `./aws-well-architected-review-ledger/` and `./aws-well-architected-review-report.md`.
- Code checked: `git -C aws-insurancelake-etl rev-parse HEAD` = `08189ae875fe61fd6d7a994289b9ac3ed612ab79` (matches). INF repo at `ca036b7`; nothing in the hackathon touched it.
- Both reports and ledgers were read as data. No review was run for this comparison. Code evidence was opened and checked at `08189ae`. Commits were found with `git blame 179c6c7..08189ae` and `git log 179c6c7..08189ae -- <file>`.
- Paths are relative to `aws-insurancelake-etl/` unless prefixed `INF/` (= `aws-insurancelake-infrastructure/`).
- Status shorthand: I = Implemented, PI = Partially Implemented, NI = Not Implemented, NA = Not Applicable, CD = Cannot Determine; `/High` etc. is the risk level on gap rows.

## Summary

Both runs are complete: 261 of 261 BPs in all seven pillars, every page retrieved by `web_fetch`, no unreadable pages. Nothing is "not reviewed". Of the 27 baseline findings, **1 is resolved** (F3, the High-risk silent drop of failed `etl-trigger` events): it is implemented in code and proven in a live drill in Dev. **3 are partly resolved** (F4 alarms and email, F18 tags, F19 playbook). For F4, only the DLQ alarm and its email are proven live; the state-machine-failed alarm, the trigger-errors alarm and the FAILED-only email are implemented in code, not yet proven in AWS. F18 is not deployed. **23 are still open**, **0 are not reviewed** and **0 are worse**. I count F10 as still open; the new report calls it "partly resolved", but neither defect the baseline named has changed in the code. The new review raises **8 new findings** (F28, F29, F31–F36). None is caused by the hackathon's new resources. F32, a missing TLS policy on the pre-existing notification topic, sits next to the change, and F28 exists only because the drill gave the reviewer something to rate. At BP level, 136 of 261 statuses are unchanged and 125 changed. Only **2 changes can be credited** to the hackathon: REL05-BP04 went from PI/High to PI/Medium, and SEC04-BP02 from NI to PI. **1 more** (PERF01-BP04) moved because of the new alarms but is about performance, so it is not creditable. **15 are re-based**: a hackathon artifact is now cited, but the move is from CD/NA to a rating. **107 are reviewer variance** (77 cite no changed file; 30 cite one but move against or independently of it). Most variance runs downward: 73 changes are worse, 5 better and 47 re-based. That is why the new report's overall maturity (3.3 vs 3.5) and its High count (5 vs 3) look worse, although every code change was an addition. Those totals must not be used either way in the write-up.

## Step 1: Integrity of the new run

| Item | Value | Source |
|---|---|---|
| Run id | `20261129T190508Z-r2x7` (not q7m2). The two other ledger folders in the root (`-BASELINE`, `.prev-20261129T190430Z`) are both q7m2, so r2x7 is the newest | `aws-well-architected-review-ledger/index.md:6`; report line 7 |
| Started | 2026-11-29T19:05:08Z; report dated 2026-11-30 | report lines 7, 29 |
| Commit recorded | ETL `08189ae875fe61fd6d7a994289b9ac3ed612ab79` ("differs from bf33d2e only in docs"); INF `ca036b7` | report line 8; `index.md:5` |
| Review mode | full, 261 BPs, Cloud Foundations in scope, no lens | report lines 10, 12, 25 |
| Pillars completed | Reliability 63/63, Operational excellence 28/28, Security 52/52, Performance efficiency 26/26, Cost optimization 33/33, Sustainability 14/14, Cloud Foundations 45/45 | report line 11 |
| Pillars not completed | none | — |
| BP pages read | 261/261. I parsed every shard: 261 rows, and every one of the 261 BP IDs appears once in each run's report compact list with the same status and risk as its ledger row (0 mismatches) | report line 13; shards S01–S69 |
| Status distribution | I 28 · PI 126 · NI 17 · NA 18 · CD 72 (45 of the CD are Cloud Foundations). Matches the shard rows | report line 22 |
| retrieval_method counts | web_fetch 261, mcp_read 0 (`aws___read_documentation` not available). Confirmed in all 261 shard rows | report line 15 |
| Unreadable pages | none (0 `page_unreadable`; 0 rows still marked `read_proof: unverified`) | report lines 14, 17; shard parse |
| Spot-check | 15 sampled, 15 passed, 0 shards redone | `spot-check.md` |

Limitations the run states, or that follow from what it states:

1. **No truncation flag.** Every row says "truncated not reported": the fetch tool reports a length but no truncation flag (report line 15; `index.md:9`). The baseline rows say "truncated false". The two runs therefore do not carry the same read proof.
2. **Lengths come from a second fetch.** The reader subagents' WebFetch returned page text but no length, so every row was first written `read_proof: unverified`. A separate verifier subagent then re-read all 261 pages, checked the quotes verbatim and wrote the length (report line 16; `verification.md`). This is agent-checked, not machine-verified.
3. **Framework index length not reported.** The TOC fetch returned no length (`index_total_length` null) and was passed through the tool's own model. Every manifest href was re-checked to open with its own BP ID (report line 20).
4. **Interruption.** A usage-limit error stopped 11 worker subagents (shards S38–S48) before they wrote their files; they were dispatched again in the same run (report line 7). All 11 shard files exist and are in `verification.md`.
5. **Orchestrator corrections.** FND02-BP01, -BP05, -BP08 and -BP10 were changed from PI to CD. SEC07-BP02 gained its missing Impact/Likelihood. One tail quote (SEC08-BP03) was corrected to the page's own spelling (report lines 17–18).
6. **Spot-check sample known in advance.** The sample was fixed by the shard plan (report line 19).
7. **Not blind to the baseline or the hackathon goals.** The user supplied the baseline to the reviewer for comparison (report line 24). The scope included `HACKATHON.md` and `hackathon/demo/` (report line 23). The new run's verdicts on baseline findings were therefore made knowing what the hackathon meant to fix, and its ratings could be anchored on or reacting to the baseline. Its ledger rows are its own work: no baseline row was copied (`baseline-comparison.md:3`).
8. **No access to AWS.** Statements about the live drill rest on `hackathon/demo/after/README.md`, not on anything the reviewer observed in AWS.

Verdict: the run is complete for all seven pillars and is used in full below.

## Step 2: Finding-level comparison (baseline F1–F27)

"Unchanged" means the cited file is not in `git diff --stat 179c6c7..08189ae` (or is in it, but the cited lines are not), so the code is the same as the baseline reviewed. BP changes marked "variance" are explained in Step 3.

| ID | Pillar | Baseline severity | Baseline BPs | New report on the same issue | Verdict | Evidence at 08189ae (file:line, commit) |
|---|---|---|---|---|---|---|
| F1 | Security | High | SEC02-BP02, SEC03-BP05 (+SEC02-BP05) | F1 High "still open". SEC02-BP02 PI/High→PI/High; SEC03-BP05 PI/High→PI/High; SEC02-BP05 PI/Medium→PI/High (variance) | Still open | `INF/lib/code_commit_stack.py:63` `iam.User(...)` with GitPush/GitPull; `lib/code_commit_stack.py:59` `iam.User(` with `:73-74` GitPull/GitPush; mirror enabled by default `lib/configuration.py:104`. All unchanged since 179c6c7 |
| F2 | Security | High | SEC11-BP08 | F2 High "still open"; SEC11-BP08 PI/High→PI/High | Still open | `lib/pipeline_stack.py:114-118` (synth = `npm install -g aws-cdk`, pip install, `cdk synth`; no approval step); `INF/lib/prerequisites/bootstrap_target_account.sh:12` (AdministratorAccess execution policy). Unchanged |
| F3 | Reliability | High | REL05-BP04 | Baseline table: "**Resolved** … drilled live" (report line 417). No finding in the new run. REL05-BP04 **PI/High→PI/Medium** | **Resolved** (in code, proven live) | DLQ: `lib/failure_alerting.py:86-95` (SSE-KMS with own key, `enforce_ssl=True`, 14-day retention), d291ce6. Own rotating CMK with `aws:SourceAccount`/`aws:SourceArn` conditions: `:63-84`, d291ce6. Depth alarm `ApproximateNumberOfMessagesVisible > 0` → owned TLS-only topic: `:97-134`, d291ce6. Attached to the trigger: `lib/step_functions_stack.py:276` (`dead_letter_queue=`), `:278` (KMS grant), `:620`, d52f37e. Duplicate S3 events: `lib/state_machine_trigger/lambda_handler.py:85-130,269-287`, 302e9ab. Replay deletes only after success: `hackathon/demo/replay_dlq.py:84-104`, 541a679. Live drill: `hackathon/demo/after/README.md:17,22-28,41-65` (483fdf7, 6e57b6f): 3 failed attempts, 1 message in the DLQ, ALARM at 16:56:27Z (6 min 4 s after the S3 event at 16:50:23.311Z), email received, replay "replayed 1 … failed 0", replayed execution Succeeded. Residual: REL05-BP04 is still PI because Glue jobs, Glue tasks and the state machine have no timeout (F12) |
| F4 | OPS / Reliability | Medium | REL06-BP03, SEC04-BP02, OPS06-BP01, REL11-BP01, REL11-BP06 | F4 Medium "partly resolved". SEC04-BP02 **NI→PI/Medium**; REL06-BP03, OPS06-BP01, REL11-BP01, REL11-BP06 held PI/Medium | **Partly resolved**: implemented in code, only partly proven in AWS | *Deployed and drilled:* DLQ alarm → alert topic → email subscription from SSM, `lib/failure_alerting.py:116-137,159-160` (d291ce6, e0aaed3, eb20051 refactor); drill images a03 (CloudWatch "Alarms (1)"), a04 (confirmed EMAIL subscription), a12, a13 (`hackathon/demo/after/README.md:18-19,25-26`). *Implemented in code, not yet proven in AWS:* state-machine `ExecutionsFailed` alarm `lib/step_functions_stack.py:281-289` and trigger `Errors` alarm `:292-301` (3b5cec5); FAILED-only email on the existing notification topic `:362-368` (eb20051). At the drill the deployed stack had only the DLQ alarm (a03 shows one alarm). *Still missing:* Test/Prod have no recipient (`lib/configuration.py:136,146` = `''`, e0aaed3); no ExecutionsTimedOut/Aborted alarm; no dashboard; no escalation path |
| F5 | OPS | Medium | OPS03-BP02, OPS04-BP02, REL08-BP02 | F5 Medium "still open"; all three held PI/Medium | Still open | `lib/pipeline_stack.py:114-118`, no `pytest`/`bandit`; no `ManualApprovalStep`. Unchanged |
| F6 | Security | Medium | SEC11-BP06, SEC06-BP04, OPS04-BP03 | F6 **High** "still open; re-rated from Medium". SEC11-BP06 NI/Medium→NI/High (variance: same code); SEC06-BP04 NI/Medium held; OPS04-BP03 PI/Medium held | Still open | `requirements.txt:4,7,8` boto3, rapidfuzz, recordlinkage unpinned (unchanged lines); `lib/glue_jobs_stack.py:174,259` `--additional-python-modules` from PyPI at run time; `lib/pipeline_stack.py:115` `npm install -g aws-cdk`. The hackathon added upper bounds `requirements.txt:3` `aws-cdk-lib<2.276.0` (4525390) and `:5` `cdk-nag>=2,<3` (9a84be1). These are caps, not hash pins, so they do not change the verdict |
| F7 | Security | Medium | SEC08-BP04, SEC03-BP01 | F7 Medium "still open" (includes F26); both held PI/Medium | Still open | `lib/data_lake_consumer_stack.py:83-84,99,164-169` (all-object read, KMS decrypt, `glue:Get*`); one Glue role `lib/glue_jobs_stack.py:365`. Unchanged |
| F8 | Security | Medium | SEC08-BP01 | F8 Medium "still open"; notes the new alerting key "does it right"; SEC08-BP01 held PI/Medium | Still open | `INF/lib/s3_bucket_zones_stack.py:179` (`sns.amazonaws.com`) and `:193` (`logs.amazonaws.com`) with no SourceAccount/SourceArn condition. INF unchanged. Contrast: the hackathon's key does use them, `lib/failure_alerting.py:80-83` (d291ce6) |
| F9 | Security | Medium | SEC07-BP02 | F9 **High** "still open; re-rated from Medium" (includes F14). SEC07-BP02 PI/Medium→PI/High (variance) | Still open | `lib/glue_scripts/lib/datatransform_dataprotection.py:30` unsalted `hashlib.sha256`; token table on the shared CMK `lib/dynamodb_stack.py:84-85`. Unchanged |
| F10 | Reliability | Medium | REL05-BP01 | F10 Medium "**partly resolved**: duplicate S3 events now idempotent". REL05-BP01 held PI/Medium | **Still open** (I disagree with "partly") | Neither defect in baseline F10 changed. Purge-then-append: `lib/glue_scripts/etl_collect_to_cleanse.py:336` `clear_partition(...)` before the append (file not in the diff). Audit after start: `lib/state_machine_trigger/lambda_handler.py:262` `start_execution` then `:311` `record_etl_job_run` (order unchanged). Duplicate handling (302e9ab, `:85-130,269-287`) is new behaviour, but baseline F10 did not name it. It belongs to F3/REL04-BP04 |
| F11 | Reliability | Medium | REL05-BP02 | F11 Medium "still open"; REL05-BP02 held PI/Medium | Still open | `lib/glue_jobs_stack.py:187,228,269` `max_concurrent_runs=10`; `lib/step_functions_stack.py:403` `ConcurrentRunsExceededException` retry only; no buffer before the trigger. Unchanged |
| F12 | Reliability | Medium | REL05-BP05 | F12 Medium "still open; not attempted"; REL05-BP05 held PI/Medium | Still open (not attempted) | The only timeout in either stack is the Lambda's: `lib/step_functions_stack.py:618` `timeout=cdk.Duration.seconds(10)`. None in `lib/glue_jobs_stack.py` (grep "timeout": 0 hits), on the Glue tasks or on the state machine |
| F13 | Security | Medium | SEC01-BP01 | F13 Medium "still open"; SEC01-BP01 held PI/Medium | Still open | `lib/configuration.py:86,119,131,141` `ACCOUNT_ID: active_account_id` for every environment. Unchanged |
| F14 | Security | Low | SEC08-BP02 | Merged into new F9; SEC08-BP02 PI/Low→PI/Medium (variance) | Still open | `lib/glue_jobs_stack.py:282-297` `CfnDataCatalogEncryptionSettings` commented out. Unchanged |
| F15 | Security | Low | SEC08-BP03, SEC03-BP03 | F15 **Medium** "still open"; both PI/Low→PI/Medium (variance) | Still open | No AWS Config, Access Analyzer or GuardDuty resources in `lib/` or `INF/lib/`. Unchanged |
| F16 | Rel / OPS / PERF | Low | REL06-BP01/02/05/07, OPS01-BP01/03/04, PERF03-BP03, PERF05-BP01/03 | F16 **Medium** "still open". 9 of 10 BPs PI/Low→PI/Medium (variance); PERF05-BP03 held | Still open | Tracing only on the state machine `lib/step_functions_stack.py:211`; the Lambda helper (`:560-628`) sets no tracing; no dashboard or EMF metric in `lib/`. Unchanged |
| F17 | Cost / Sus | Low | COST03-BP03, SUS04-BP01, SEC07-BP04 | F17 Low "still open"; COST03-BP03, SUS04-BP01 held; SEC07-BP04 PI/Low→PI/Medium (variance) | Still open | INF lifecycle has only noncurrent-version expiry (`INF/lib/s3_bucket_zones_stack.py:228-246`). Unchanged |
| F18 | Cost | Low | COST03-BP01 | F18 Low "**partly resolved**" (INF untagged; expiry not acted on). COST03-BP01 held PI/Low | **Partly resolved**: in code, not deployed | `<prefix>:owner` and `<prefix>:expires-on` tags: `lib/tagging.py:14-26,42-53,98-105`; values `lib/configuration.py:115-116,126-128,137-138,147-148` (all bf33d2e). This is what the baseline recommended. Not deployed yet. INF tagging unchanged; nothing acts on `expires-on` |
| F19 | OPS | Low | OPS05-BP01, OPS05-BP02, REL12-BP01 | F19 **Medium** "**partly resolved**" (no escalation, alarm text does not link the playbook, replay is manual). All three PI/Low→PI/Medium (variance, against the direction of the change) | **Partly resolved** (docs) | `docs/troubleshooting_missing_table.md:1-203`, a playbook keyed by `execution_id` (f940281; title fix 08189ae), linked from `README.md` (f940281). Alarm descriptions `lib/failure_alerting.py:120-123` do not link it |
| F20 | Reliability | Low | REL09-BP01/02/05, REL13-BP02/05 | F20 **High** "still open; re-rated from Low". REL09-BP05 PI/Low→**NI/High**; the other four PI/Low→PI/Medium (all variance) | Still open | PITR `lib/dynamodb_stack.py:50-51`; RPO/RTO left to administrators `docs/well_architected.md:103`; no Object Lock, Backup vault or cross-account copy. Unchanged |
| F21 | Reliability | Low | REL08-BP04 | F21 Low "still open"; REL08-BP04 held PI/Low | Still open | `lib/glue_jobs_stack.py:299-305` `BucketDeployment` to fixed prefix `etl`. Unchanged |
| F22 | Cost | Low | COST04-BP01, COST05-BP02, COST07-BP01 | Split into F22 **Medium** and F31 Low; COST04-BP01 PI/Low→PI/Medium (variance); others held | Still open | No `execution_class` on Glue jobs and no Budget in `lib/` (grep: 0); `docs/overview_cost.md` unchanged |
| F23 | Security | Low | SEC05-BP02 | F23 **Medium** "still open"; SEC05-BP02 PI/Low→PI/Medium (variance) | Still open | `INF/lib/vpc_stack.py:87` shared SG, `:92` `allow_all_outbound=True`. Unchanged |
| F24 | Reliability | Low | REL01-BP01 | F24 **Medium** "still open"; REL01-BP01 PI/Low→PI/Medium (variance) | Still open | No Service Quotas or Quota Monitor in `lib/`/`INF/lib/`; only `lib/glue_jobs_stack.py:187` concurrency cap. Unchanged |
| F25 | Security / PERF | Low | SEC11-BP02, PERF01-BP02 | F25 **Medium** and F34 Low "still open"; SEC11-BP02 PI/Low→PI/Medium (variance); PERF01-BP02 held | Still open | `CONTRIBUTING.md` has no secure-coding section (grep: 0); no ADRs in `docs/`. Unchanged |
| F26 | Security | Low | SEC02-BP01 | Merged into new F7; SEC02-BP01 PI/Low→PI/Medium (variance) | Still open | No human principal inventory; one Glue role `lib/glue_jobs_stack.py:365`. Unchanged |
| F27 | Performance | Low | PERF05-BP04 | F27 Low "still open", now also citing the CDK cap; PERF05-BP04 held PI/Low | Still open | `lib/glue_jobs_stack.py:271` entity match on `glue_version='4.0'`. The hackathon added `requirements.txt:3` `aws-cdk-lib<2.276.0` (4525390), a deliberate cap that holds CDK back (see Step 4) |

Totals: Resolved 1 · Partly resolved 3 · Still open 23 · Not reviewed 0 · Worse 0 (27).

## Step 3: BP-level delta (all 261 BPs)

How each change is classified:

- **(a) improved**: a hackathon commit changed the code or docs the new row cites, and the status or risk moved in the direction that change explains. Creditable.
- **(a) partial**: a hackathon change moved the status, but the BP's real subject is not addressed. Not creditable.
- **(a) re-based**: the new row cites a hackathon artifact (drill doc, playbook, alarms), but the move is from Cannot Determine or Not Applicable to a rating. That changes what the reviewer judged and is not a like-for-like improvement or regression. Not creditable.
- **(b) variance**: the status changed, but either no changed file or line is in the new evidence (77 rows), or a changed file is cited only as context and the move goes against, or is independent of, what the change did (30 rows). An addition cannot lower a rating. Not creditable either way.

Counts:

| Bucket | BPs |
|---|---|
| Unchanged (status and risk identical) | 136 (91 workload + 45 Cloud Foundations) |
| Changed | 125 (86 status changes, 39 risk-only changes) |
| … of which better / worse / re-based (to or from CD or NA) | 5 / 73 / 47 |
| (a) improved, creditable | **2**: REL05-BP04, SEC04-BP02 |
| (a) partial, not creditable | 1: PERF01-BP04 |
| (a) re-based, not creditable | 15 |
| (b) variance | 107 (30 cite a changed file as context, 77 cite none) |

The 5 "better" moves: REL05-BP04 and SEC04-BP02, both (a); PERF01-BP04, (a) partial; COST08-BP02 PI→I, (b), because the DLQ is not a demand buffer; SUS03-BP02 PI→I, (b), unchanged code.

Hackathon-targeted BPs that held their status: REL06-BP03, REL11-BP01, REL11-BP06 and OPS06-BP01 (F4) stay PI/Medium. REL05-BP05 (F12, not attempted) stays PI/Medium. COST03-BP01 (F18) stays PI/Low. The F19 BPs (OPS05-BP01, OPS05-BP02, REL12-BP01) went PI/Low→PI/Medium, which is (b) against the direction of the change.

#### Reliability (63)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| REL01-BP01 | Aware of service quotas and constraints | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL01-BP02 | Manage service quotas across accounts and regions | CD | CD | no |  |
| REL01-BP03 | Accommodate fixed service quotas and constraints through architecture | I | PI/Medium | yes (worse) | **(b) variance.** cites the alarms as context; the quota handling it judges is unchanged. |
| REL01-BP04 | Monitor and manage quotas | CD | NI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL01-BP05 | Automate quota management | CD | NI/Low | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (playbook has no quota step; the gap is no quota automation (unchanged)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL01-BP06 | Verify that a sufficient gap exists between the current quotas and the maximum usage to accommodate failover | NA | NA | no |  |
| REL02-BP01 | Use highly available network connectivity for your workload public endpoints | NA | NA | no |  |
| REL02-BP02 | Provision redundant connectivity between private networks in the cloud and on-premises environments | NA | NA | no |  |
| REL03-BP01 | Choose how to segment your workload | I | I | no |  |
| REL03-BP02 | Build services focused on specific business domains and functionality | I | NA | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL03-BP03 | Provide service contracts per API | I | NA | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL04-BP01 | Identify the kind of distributed systems you depend on | I | PI/Medium | yes (worse) | **(b) variance.** cites the DLQ as a positive; marks it down for missing Glue/SFN timeouts (unchanged, F12). |
| REL04-BP02 | Implement loosely coupled dependencies | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL04-BP03 | Do constant work | NA | NA | no |  |
| REL04-BP04 | Make mutating operations idempotent | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL05-BP01 | Implement graceful degradation to transform applicable hard dependencies into soft dependencies | PI/Medium | PI/Medium | no | Held PI/Medium; DLQ cited as a positive, purge-then-append unchanged (F10). |
| REL05-BP02 | Throttle requests | PI/Medium | PI/Medium | no | Held PI/Medium (F11). |
| REL05-BP03 | Control and limit retry calls | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL05-BP04 | Fail fast and limit queues | PI/High | PI/Medium | yes (better) | **(a) improved.** d291ce6 `lib/failure_alerting.py:86-95` (SSE-KMS, TLS-only DLQ, 14 d) and `:116-134` (depth alarm to owned topic); d52f37e `lib/step_functions_stack.py:276-278,620` (DLQ attached to trigger). Drilled live. Still PI because Glue/SFN have no timeouts (F12, not attempted). |
| REL05-BP05 | Set client timeouts | PI/Medium | PI/Medium | no | F12 target, not attempted. Held PI/Medium. |
| REL05-BP06 | Make systems stateless where possible | I | I | no |  |
| REL05-BP07 | Implement emergency levers | CD | NI/Low | yes (re-based) | **(b) variance.** cited range `lib/step_functions_stack.py:553-628` includes the DLQ parameter, but the gap (no reserved concurrency or "pause" lever) is unchanged. |
| REL06-BP01 | Monitor all components for the workload (Generation) | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites the alarms as a positive; risk rose anyway. |
| REL06-BP02 | Define and calculate metrics (Aggregation) | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites the playbook as a positive; risk rose anyway. |
| REL06-BP03 | Send notifications with real-time processing and alarming | PI/Medium | PI/Medium | no | F4 target. Held PI/Medium; new row cites the 3 alarms (d291ce6, 3b5cec5) and flags no Test/Prod recipient. |
| REL06-BP04 | Automate responses to alarms | PI/Low | PI/Low | no |  |
| REL06-BP05 | Analyze logs | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL06-BP06 | Regularly review monitoring scope and metrics | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (alarms `lib/failure_alerting.py:116-134`, `lib/step_functions_stack.py:281-301`; the gap is no review cadence), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL06-BP07 | Monitor end-to-end tracing of requests through your system | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites the playbook; the gap (no Lambda tracing) is unchanged. |
| REL07-BP01 | Use automation when obtaining or scaling resources | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL07-BP02 | Obtain resources upon detection of impairment to a workload | PI/Low | PI/Medium | yes (worse) | **(b) variance.** the baseline gap was "no alarms detect impairment". The alarms now exist (3b5cec5), yet risk rose Low→Medium. Against the direction of the change. |
| REL07-BP03 | Obtain resources upon detection that more resources are needed for a workload | I | I | no |  |
| REL07-BP04 | Load test your workload | CD | NI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL08-BP01 | Use runbooks for standard activities such as deployment | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL08-BP02 | Integrate functional testing as part of your deployment | PI/Medium | PI/Medium | no |  |
| REL08-BP03 | Integrate resilience testing as part of your deployment | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (manual drill `hackathon/demo/after/README.md:16-33` (483fdf7)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL08-BP04 | Deploy using immutable infrastructure | PI/Low | PI/Low | no |  |
| REL08-BP05 | Deploy changes with automation | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL09-BP01 | Identify and back up all data that needs to be backed up, or reproduce the data from sources | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL09-BP02 | Secure and encrypt backups | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL09-BP03 | Perform data backup automatically | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL09-BP04 | Perform periodic recovery of the data to verify backup integrity and processes | CD | CD | no |  |
| REL09-BP05 | Implement cyber resilience for backup data | PI/Low | NI/High | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL10-BP01 | Deploy the workload to multiple locations | I | I | no |  |
| REL10-BP02 | Automate recovery for components constrained to a single location | I | NA | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL10-BP03 | Use bulkhead architectures to limit scope of impact | NA | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL11-BP01 | Monitor all components of the workload to detect failures | PI/Medium | PI/Medium | no | F4 target. Held PI/Medium; new row cites the alarms and flags no TimedOut, dependency-Lambda or dashboard coverage. |
| REL11-BP02 | Fail over to healthy resources | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL11-BP03 | Automate healing on all layers | I | PI/Medium | yes (worse) | **(b) variance.** marks it down for the manual replay (541a679). Before the change, a failed trigger event was dropped with nothing to replay. |
| REL11-BP04 | Rely on the data plane and not the control plane during recovery | NA | I | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (`hackathon/demo/replay_dlq.py:85-104` data-plane calls (541a679)), but the move from NA to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL11-BP05 | Use static stability to prevent bimodal behavior | NA | I | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL11-BP06 | Send notifications when events impact availability | PI/Medium | PI/Medium | no | F4 target. Held PI/Medium; flags Test/Prod with no email. |
| REL11-BP07 | Architect your product to meet availability targets and uptime service level agreements (SLAs) | CD | CD | no |  |
| REL12-BP01 | Use playbooks to investigate failures | PI/Low | PI/Medium | yes (worse) | **(b) variance.** playbook added (f940281), yet risk rose Low→Medium. Against the direction of the change. |
| REL12-BP02 | Perform post-incident analysis | CD | CD | no |  |
| REL12-BP03 | Test scalability and performance requirements | CD | NI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL12-BP04 | Test resilience using chaos engineering | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (one manual drill `hackathon/demo/after/README.md:7-10` and `replay_dlq.py` (541a679)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL12-BP05 | Conduct game days regularly | CD | PI/Low | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (one rehearsed drill `hackathon/demo/before|after/README.md` (503ce7f, 483fdf7)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL13-BP01 | Define recovery objectives for downtime and data loss | CD | NI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL13-BP02 | Use defined recovery strategies to meet the recovery objectives | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| REL13-BP03 | Test disaster recovery implementation to validate the implementation | CD | NI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (the only drill is the in-Region DLQ replay; the gap is no DR test (unchanged)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| REL13-BP04 | Manage configuration drift at the DR site or Region | NA | NA | no |  |
| REL13-BP05 | Automate recovery | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites the DLQ, alarms and playbook as positives; risk rose anyway. |

#### Operational excellence (28)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| OPS01-BP01 | Develop application telemetry | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS01-BP02 | Develop user experience telemetry | NA | NA | no |  |
| OPS01-BP03 | Develop dependency telemetry | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites the new alarms (3b5cec5) as a positive; risk rose anyway. |
| OPS01-BP04 | Develop distributed tracing | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS02-BP01 | Develop key performance indicators | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (alarms `lib/failure_alerting.py:116-134`, `lib/step_functions_stack.py:281-301`; the gap is no KPI), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS02-BP02 | Create actionable insights with dashboards | NI/Low | NI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS02-BP03 | Regularly analyze workload metrics | CD | PI/Low | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (static alarm thresholds `lib/failure_alerting.py:116-134,193-204`), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS02-BP04 | Regularly analyze workload logs | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (playbook `docs/troubleshooting_missing_table.md:123-126` (f940281)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS02-BP05 | Regularly analyze workload traces | CD | PI/Low | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (playbook `docs/troubleshooting_missing_table.md` (f940281); the gap is Lambda tracing (unchanged)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS02-BP06 | Augment observability with AI assistants | CD | CD | no |  |
| OPS03-BP01 | Adopt a configuration, build, and release pipeline | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS03-BP02 | Test and validate any and all changes | PI/Medium | PI/Medium | no |  |
| OPS03-BP03 | Implement practices to improve code quality | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS03-BP04 | Fully automate integration and deployment | I | PI/Low | yes (worse) | **(b) variance.** cites the tags as a positive; marks it down for no test stage (unchanged `lib/pipeline_stack.py`). |
| OPS03-BP05 | Design for efficient patch management | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites unchanged lines of `requirements.txt` (boto3, rapidfuzz, recordlinkage). The hackathon's lines 3 and 5 added upper bounds and did not unpin anything. |
| OPS04-BP01 | Employ and test safe deployment strategies | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS04-BP02 | Automate testing and rollback | PI/Medium | PI/Medium | no |  |
| OPS04-BP03 | Develop and test rollout for consuming external dependencies | PI/Medium | PI/Medium | no |  |
| OPS05-BP01 | Develop and test runbooks to perform procedures | PI/Low | PI/Medium | yes (worse) | **(b) variance.** the replay script, drill and playbook were added (541a679, 483fdf7, f940281), yet risk rose Low→Medium. Against the direction of the change. |
| OPS05-BP02 | Develop and test playbooks to respond to incidents | PI/Low | PI/Medium | yes (worse) | **(b) variance.** playbook added (f940281); risk rose Low→Medium because the alarm text does not link it. Against the direction of the change. |
| OPS05-BP03 | Create support plans for production workloads | CD | CD | no |  |
| OPS05-BP04 | Assess operational readiness | CD | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| OPS06-BP01 | Create actionable alerts | PI/Medium | PI/Medium | no | F4 target. Held PI/Medium; alarms now carry response text. |
| OPS06-BP02 | Automate responses to events | I | PI/Low | yes (worse) | **(b) variance.** cites idempotent duplicates (302e9ab) and the manual replay (541a679); marks it down for "no alarm-driven remediation". Before the change, failed trigger events had no remediation path at all. |
| OPS06-BP03 | Define escalation paths | CD | NI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (one SSM-configured address `lib/configuration.py:125` (e0aaed3); the gap is no escalation path (pre-existing)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS07-BP01 | Perform post-incident analysis | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (drill timeline `hackathon/demo/after/README.md:37-65` (483fdf7, 6e57b6f)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS07-BP02 | Identify and drive improvements | CD | PI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (`HACKATHON.md:12-35` (3ee1bc7)), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| OPS07-BP03 | Perform knowledge management | I | PI/Medium | yes (worse) | **(b) variance.** the new playbook has no owner or review date; the older docs that earned I in the baseline are unchanged. |

#### Security (52)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| SEC01-BP01 | Separate workloads using accounts | PI/Medium | PI/Medium | no |  |
| SEC01-BP02 | Identify and validate control objectives | CD | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC01-BP03 | Stay up to date with security threats and recommendations | CD | PI/Medium | yes (re-based) | **(b) variance.** cites unchanged lines of `requirements.txt`. |
| SEC01-BP04 | Reduce security management scope | I | I | no |  |
| SEC01-BP05 | Automate deployment of standard security controls | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC01-BP06 | Identify threats and prioritize mitigations using a threat model | CD | CD | no |  |
| SEC01-BP07 | Evaluate and implement new security services and features regularly | CD | CD | no |  |
| SEC02-BP01 | Identify principals and identity use-cases | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC02-BP02 | Use temporary credentials | PI/High | PI/High | no |  |
| SEC02-BP03 | Store and use secrets securely | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC02-BP04 | Rely on a centralized identity provider for users and machines | CD | CD | no |  |
| SEC02-BP05 | Audit and rotate credentials periodically | PI/Medium | PI/High | yes (worse) | **(b) variance.** cites the new key's rotation as a positive; the gap is the INF git-mirror IAM user (unchanged). |
| SEC03-BP01 | Grant least privilege access in workload components | PI/Medium | PI/Medium | no |  |
| SEC03-BP02 | Use scalable and centralized permissions management in your workload | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC03-BP03 | Analyze public and cross-account access | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC03-BP04 | Share resources securely within your organization | I | CD | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC03-BP05 | Share resources securely with a third party | PI/High | PI/High | no |  |
| SEC04-BP01 | Configure service and application logging | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC04-BP02 | Prepare metrics, alarms, and dashboards | NI/Medium | PI/Medium | yes (better) | **(a) improved.** d291ce6 `lib/failure_alerting.py:116-134` (DLQ alarm, deployed and drilled); 3b5cec5 `lib/step_functions_stack.py:281-301` (SFN-failed and trigger-errors alarms, code only, not deployed). |
| SEC05-BP01 | Create network layers | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC05-BP02 | Control traffic flow within your network layers | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC05-BP03 | Implement inspection-based protection | NA | PI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC05-BP04 | Automate network protection | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC06-BP01 | Perform vulnerability management | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites unchanged lines of `requirements.txt`. |
| SEC06-BP02 | Provision compute from hardened images | NA | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC06-BP03 | Reduce manual management and interactive access | I | I | no |  |
| SEC06-BP04 | Validate software integrity | NI/Medium | NI/Medium | no |  |
| SEC06-BP05 | Automate compute protection | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC07-BP01 | Understand your data classification scheme | CD | PI/Medium | yes (re-based) | **(b) variance.** cites the tag constants (`lib/tagging.py:10-15`); the gap is no sensitivity tag or map (unchanged). |
| SEC07-BP02 | Apply data protection controls based on data sensitivity | PI/Medium | PI/High | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC07-BP03 | Automate identification and classification | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC07-BP04 | Define scalable data lifecycle management | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC08-BP01 | Implement secure key management | PI/Medium | PI/Medium | no |  |
| SEC08-BP02 | Enforce encryption at rest | PI/Low | PI/Medium | yes (worse) | **(b) variance.** cites the new alerting key as a positive; the gap is one data-lake CMK (INF, unchanged). |
| SEC08-BP03 | Automate data at rest protection | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC08-BP04 | Enforce access control | PI/Medium | PI/Medium | no |  |
| SEC09-BP01 | Implement secure key and certificate management | NA | NA | no |  |
| SEC09-BP02 | Enforce encryption in transit | I | PI/Low | yes (worse) | **(b) variance.** the notification topic `lib/step_functions_stack.py:89-95` has had no `enforce_ssl` since before 179c6c7; the baseline did not check topics. Pre-existing gap, newly noticed. eb20051 added an email subscriber to that topic but did not change its policy. |
| SEC09-BP03 | Authenticate network communications | I | I | no |  |
| SEC10-BP01 | Identify key personnel and external resources | CD | CD | no |  |
| SEC10-BP02 | Develop incident management plans | CD | CD | no |  |
| SEC10-BP03 | Develop and test security incident response playbooks | CD | CD | no |  |
| SEC10-BP04 | Run simulations | CD | CD | no |  |
| SEC10-BP05 | Establish a framework for learning from incidents | CD | CD | no |  |
| SEC11-BP01 | Embed security ownership in workload teams, and train for application security | CD | CD | no |  |
| SEC11-BP02 | Follow established secure coding guidelines | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC11-BP03 | Automate testing throughout the development and release lifecycle | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC11-BP04 | Perform regular penetration testing | CD | CD | no |  |
| SEC11-BP05 | Conduct code reviews | CD | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC11-BP06 | Centralize services for packages and dependencies | NI/Medium | NI/High | yes (worse) | **(b) variance.** same code as the baseline. Risk Medium→High is a re-rating (the new report says so). |
| SEC11-BP07 | Deploy software programmatically | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SEC11-BP08 | Regularly assess security properties of the pipelines | PI/High | PI/High | no |  |

#### Performance efficiency (26)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| PERF01-BP01 | Validate requirements align to business needs | CD | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF01-BP02 | Evaluate the trade-offs between performance and other non-functional requirements | PI/Low | PI/Low | no |  |
| PERF01-BP03 | Derive and establish KPIs that validate adherence to your performance requirements | CD | NI/Medium | yes (re-based) | **(a) re-based, not creditable.** The new row cites a hackathon artifact (failure alarms only; the gap is no performance KPI), but the move from CD to a rated status changes what the reviewer judged. It is not a like-for-like improvement. |
| PERF01-BP04 | Establish criteria for performance degradation alerts and tolerances | NI/Low | PI/Medium | yes (better) | **(a) partial, not creditable.** Status rose because failure alarms now exist (d291ce6 `lib/failure_alerting.py:116-134`; 3b5cec5 `lib/step_functions_stack.py:281-301`). The BP is about performance degradation, and the row itself says no duration or latency alarm exists. Risk Low→Medium is variance. |
| PERF02-BP01 | Select the best compute options for your workload | I | I | no |  |
| PERF02-BP02 | Collect compute-related metrics | PI/Low | PI/Low | no |  |
| PERF02-BP03 | Configure and right-size compute resources | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF02-BP04 | Scale your compute resources dynamically | I | I | no |  |
| PERF02-BP05 | Use optimized hardware-based compute accelerators | NA | NA | no |  |
| PERF03-BP01 | Use a purpose-built data store that best supports your data access and storage requirements | I | I | no |  |
| PERF03-BP02 | Evaluate available configuration options for data store | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF03-BP03 | Collect and record data store performance metrics | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF03-BP04 | Implement strategies to improve query performance in data store | I | I | no |  |
| PERF03-BP05 | Implement data access patterns that utilize caching | NA | NA | no |  |
| PERF04-BP01 | Understand how networking impacts performance | NA | CD | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF04-BP02 | Evaluate available networking features | I | CD | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF04-BP03 | Choose appropriate dedicated connectivity or VPN for your workload | NA | NA | no |  |
| PERF04-BP04 | Use load balancing to distribute traffic across multiple resources | NA | NA | no |  |
| PERF04-BP05 | Choose network protocols to improve performance | NA | NA | no |  |
| PERF04-BP06 | Choose your workload's location based on network requirements | NA | I | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF04-BP07 | Optimize network configuration based on metrics | NA | NA | no |  |
| PERF05-BP01 | Use monitoring solutions to understand the areas where performance is most critical | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF05-BP02 | Evaluate your workload performance | CD | NI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| PERF05-BP03 | Use automation to proactively remediate performance-related issues | PI/Low | PI/Low | no |  |
| PERF05-BP04 | Keep your workload and services up-to-date | PI/Low | PI/Low | no | Held PI/Low. The new row notes the hackathon's `aws-cdk-lib<2.276.0` cap (4525390). |
| PERF05-BP05 | Review metrics at regular intervals | CD | CD | no |  |

#### Cost optimization (33)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| COST01-BP01 | Establish cloud budgets and forecasts | CD | PI/Medium | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST01-BP02 | Implement goals and targets | CD | CD | no |  |
| COST01-BP03 | Track project lifecycle | I | PI/Low | yes (worse) | **(b) variance.** cites the new tags (bf33d2e `lib/tagging.py:42-53`) as a positive and then marks the BP down for "no review cadence". Adding tags cannot lower the status. |
| COST01-BP04 | Keep up-to-date with new service releases | CD | CD | no |  |
| COST02-BP01 | Implement granular resource tagging for workload cost allocation | I | PI/Low | yes (worse) | **(b) variance.** cites the new tags (bf33d2e) as a positive; marks it down for "no tag-compliance rule" (unchanged). |
| COST02-BP02 | Allocate costs based on workload metrics and business outcomes | CD | CD | no |  |
| COST02-BP03 | Monitor cost proactively | CD | PI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST03-BP01 | Track resources over their lifetime | PI/Low | PI/Low | no | F18 target. Held PI/Low; INF untagged, expiry not acted on. |
| COST03-BP02 | Implement efficient resource lifecycle management | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST03-BP03 | Enforce data retention policies | PI/Low | PI/Low | no |  |
| COST04-BP01 | Define network and data transfer infrastructure costs | PI/Low | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST04-BP02 | Perform data transfer modeling | NA | PI/Low | yes (re-based) | **(b) variance.** cites tags as a positive; the gap is the cost table (unchanged `docs/overview_cost.md`). |
| COST04-BP03 | Optimize services to reduce data transfer costs | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST05-BP01 | Identify workload requirements for cost | CD | PI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST05-BP02 | Analyze all components of the workload | PI/Low | PI/Low | no |  |
| COST05-BP03 | Analyze the total cost of ownership of each component | CD | I | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST05-BP04 | Select software with cost-effective licensing | I | I | no |  |
| COST05-BP05 | Select components for business-value-driven cost optimization | I | I | no |  |
| COST05-BP06 | Perform continuous cost analysis | CD | PI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST06-BP01 | Perform cost modeling | I | PI/Medium | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST06-BP02 | Select resource type, size, and number based on data | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST06-BP03 | Select resource type, size, and number automatically based on metrics | I | I | no |  |
| COST06-BP04 | Consider using shared resources | I | I | no |  |
| COST07-BP01 | Perform pricing model analysis | PI/Low | PI/Low | no |  |
| COST07-BP02 | Choose Regions based on cost | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| COST07-BP03 | Select third-party agreements with cost-efficient terms | NA | NA | no |  |
| COST08-BP01 | Perform an analysis on the workload demand | CD | CD | no |  |
| COST08-BP02 | Implement a buffer or throttle to manage demand | PI/Low | I | yes (better) | **(b) variance.** credits the DLQ and the duplicate handling, but a DLQ catches failed trigger events and does not buffer or throttle demand. The gap the baseline named (Glue `ConcurrentRunsExceeded` fails after 4 retries, `lib/step_functions_stack.py:395-413`) is unchanged. **Do not credit.** |
| COST08-BP03 | Deploy resources dynamically | I | I | no |  |
| COST09-BP01 | Develop a workload review process | CD | CD | no |  |
| COST09-BP02 | Continuously review and optimize the workload | CD | CD | no |  |
| COST10-BP01 | Perform automation for operations | I | PI/Low | yes (worse) | **(b) variance.** cites alarms and tags as positives; marks it down for "no automated cleanup; replay manual". The hackathon removed no automation. |
| COST10-BP02 | Use generative AI services and solutions for efficiency | CD | CD | no |  |

#### Sustainability (14)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| SUS01-BP01 | Understand your resource usage efficiency | CD | NI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SUS01-BP02 | Create dashboards to combine resource usage efficiency and environmental impact data | CD | NI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SUS01-BP03 | Select Regions that align to your sustainability goals | CD | NI/Low | yes (re-based) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SUS02-BP01 | Implement elasticity for variable workloads | I | I | no |  |
| SUS02-BP02 | Provision development, build, and test resources dynamically | I | PI/Low | yes (worse) | **(b) variance.** marks it down because the Dev `expires-on` tag (bf33d2e `lib/configuration.py:128`) is "only a tag". The baseline evidence (CDK teardown) is unchanged. |
| SUS02-BP03 | Match resource use to business need | I | I | no |  |
| SUS02-BP04 | Define the baseload for predictable and steady-state workloads | NA | NA | no |  |
| SUS03-BP01 | Optimize workloads for high resource usage efficiency | I | PI/Low | yes (worse) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SUS03-BP02 | Flatten demand peaks for consistently high resource utilization | PI/Low | I | yes (better) | **(b) variance.** The new evidence cites only files or lines unchanged since 179c6c7. |
| SUS03-BP03 | Use the most resource-efficient computational approach | I | I | no |  |
| SUS03-BP04 | Use purpose-built, energy efficient hardware tailored to your workload | I | I | no |  |
| SUS04-BP01 | Eliminate unnecessary data | PI/Low | PI/Low | no |  |
| SUS04-BP02 | Select appropriate file formats, compression, and software implementation | I | I | no |  |
| SUS04-BP03 | Implement distributed systems appropriately | I | I | no |  |

#### Cloud Foundations (45)

| BP | Title | Baseline | New | Changed | Cause / note |
|---|---|---|---|---|---|
| FND01-BP01 | Establish management account and organizational structure | CD | CD | no | Org-level evidence not in scope in either run |
| FND01-BP02 | Establish ownership for billing, security, and operations | CD | CD | no | Org-level evidence not in scope in either run |
| FND01-BP03 | Establish boundaries and scopes for your environments | CD | CD | no | Org-level evidence not in scope in either run |
| FND01-BP04 | Establish a strategy for experimental and temporary environments | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP01 | Protect account root users, and establish alternate contacts | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP02 | Use strong sign-in mechanisms | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP03 | Employ a centralized identity provider | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP04 | Establish controls to manage access based on lifecycle | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP05 | Grant least privilege access | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP06 | Define permission guardrails for your organization | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP07 | Implement data perimeter controls to help prevent unintended access | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP08 | Audit and rotate credentials periodically | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP09 | Establish a process to continually review and refine permissions | CD | CD | no | Org-level evidence not in scope in either run |
| FND02-BP10 | Establish workload and machine identity federation | CD | CD | no | Org-level evidence not in scope in either run |
| FND03-BP01 | Define observability standards and policies | CD | CD | no | Org-level evidence not in scope in either run |
| FND03-BP02 | Establish central, cross-account observability capabilities | CD | CD | no | Org-level evidence not in scope in either run |
| FND03-BP03 | Establish centralized event monitoring and response | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP01 | Implement standardized attribution policies | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP02 | Establish an organization view of cloud inventory and dependencies | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP03 | Establish standard repositories of shared resources and patterns | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP04 | Implement mechanisms for patch management | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP05 | Establish service quota management | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP06 | Establish centralized backup standards and mechanisms | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP07 | Establish cross-Region replication and failover capabilities | CD | CD | no | Org-level evidence not in scope in either run |
| FND04-BP08 | Establish resilience testing tooling | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP01 | Shift compliance checks left with proactive controls | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP02 | Establish emergency access mechanisms | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP03 | Configure audit logging of cloud operations | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP04 | Configure standardized locations for logs, traces, and metrics | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP05 | Maintain an auditable cloud inventory record | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP06 | Remediate non-compliant resources | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP07 | Implement threat detection mechanisms | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP08 | Employ vulnerability and patch management controls | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP09 | Establish security tooling for investigating incidents | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP10 | Prepare forensic capabilities | CD | CD | no | Org-level evidence not in scope in either run |
| FND05-BP11 | Establish encryption and key management standards | CD | CD | no | Org-level evidence not in scope in either run |
| FND06-BP01 | Configure detailed cost information sources | CD | CD | no | Org-level evidence not in scope in either run |
| FND06-BP02 | Standardize cost attribution categories | CD | CD | no | Org-level evidence not in scope in either run |
| FND06-BP03 | Configure billing and cost management tools | CD | CD | no | Org-level evidence not in scope in either run |
| FND06-BP04 | Optimize software licensing and third-party agreements | CD | CD | no | Org-level evidence not in scope in either run |
| FND06-BP05 | Establish organizational metrics to track optimization efforts | CD | CD | no | Org-level evidence not in scope in either run |
| FND06-BP06 | Build strategies for commitment discounts and volume-based pricing | CD | CD | no | Org-level evidence not in scope in either run |
| FND07-BP01 | Define your network and connectivity strategy and centralized resources | CD | CD | no | Org-level evidence not in scope in either run |
| FND07-BP02 | Implement centralized network protection controls | CD | CD | no | Org-level evidence not in scope in either run |
| FND07-BP03 | Establish centralized DNS management | CD | CD | no | Org-level evidence not in scope in either run |

## Step 4: New findings and regressions

### Findings in the new report that are not in the baseline

The new report's IDs jump from F29 to F31; there is no F30.

| New ID | Severity | BPs | What | Caused by a hackathon change? | Evidence |
|---|---|---|---|---|---|
| F28 | Medium | REL12-BP04, REL08-BP03 | Resilience testing is one manual drill, not code, not scheduled | **No, pre-existing gap.** The baseline rated both BPs CD (no evidence). The hackathon's drill gave the reviewer something to rate, and it rated the missing automation. A side effect of new evidence, not a regression | `hackathon/demo/after/README.md:7-10` (483fdf7); no FIS template or scheduled test in `lib/` |
| F29 | Medium | SEC02-BP03 | Excel workbook passwords can sit in spec config files; no secret scanning in CI | **No, pre-existing, newly noticed.** The baseline rated SEC02-BP03 Implemented | `lib/glue_scripts/etl_collect_to_cleanse.py:158-159` (file not in the diff); `.gitlab-ci.yml` SAST only |
| F31 | Low | COST02-BP03, COST04-BP02/03, COST05-BP01/02/06, COST06-BP02, COST07-BP01/02 | Cost review, transfer-model and pricing-model gaps | **No, pre-existing** (partly split out of baseline F22) | `docs/overview_cost.md` unchanged |
| F32 | Low | SEC09-BP02 | `etl-notification-topic` has no `enforce_ssl` | **No, pre-existing, newly noticed, but next to the change.** The topic definition `lib/step_functions_stack.py:89-95` is unchanged since 179c6c7; the baseline checked only buckets. eb20051 added a FAILED-only email subscription to this topic (`:362-368`, not yet deployed), which makes the topic more important. The hackathon's own new topic does enforce TLS (`lib/failure_alerting.py:103`). One-line fix | `lib/step_functions_stack.py:89-95`, `:362-368` (eb20051) |
| F33 | Low | SUS01-BP01/02/03 | No sustainability KPI, dashboard or Region criterion | **No, pre-existing** (the baseline rated all three CD) | — |
| F34 | Low | PERF01-BP02, PERF02-BP02/03, PERF03-BP02, SUS03-BP01 | Sizing and trade-offs not backed by measurements | **No, pre-existing** (partly baseline F25) | `lib/glue_jobs_stack.py:193-195` unchanged |
| F35 | Low | REL05-BP03, REL05-BP07, OPS06-BP02, PERF05-BP03, REL12-BP05 | No error classification; non-retryable trigger errors are retried; no "pause intake" lever; no game days | **No, pre-existing, in the area of the change.** The handler raised `RuntimeError` on every `ClientError` before the hackathon too. 302e9ab added only the duplicate exception (`lambda_handler.py:269-287`), and `:288` (the raise) is unchanged. Since the DLQ was added, those events land in the DLQ instead of being dropped, which is better, not worse | `lib/state_machine_trigger/lambda_handler.py:288` |
| F36 | Low | OPS02-BP03/05, OPS03-BP03/04 | No metric or trace review cadence; reviews and Dev deploys not enforced | **No, pre-existing** | — |

Severity re-ratings of continuing findings, all on unchanged code and all variance, never caused by the hackathon: F6 Medium→High, F9 Medium→High, F20 Low→High, F15/F16/F23/F24/F25 Low→Medium, F19 Low→Medium (F19 was rated up although the playbook was added).

### Resources the hackathon added, checked one by one

| Added item | Where (commit) | Did the new review raise a finding on it? | My check of the code |
|---|---|---|---|
| Customer-managed KMS key for the DLQ and alert topic | `lib/failure_alerting.py:63-84` (d291ce6) | No. Cited as a positive (F8 note, SEC08-BP02 evidence) | Rotation on (`:68`). The `cloudwatch.amazonaws.com` statement is conditioned on `aws:SourceAccount` and `aws:SourceArn` = this account's alarms (`:80-83`). `resources=['*']` in a key policy means "this key" |
| SQS DLQ | `lib/failure_alerting.py:86-95` (d291ce6) | No | SSE-KMS with the own key, `enforce_ssl=True`, 14 days, removal policy per environment |
| Alert SNS topic and its policy | `lib/failure_alerting.py:97-114` (d291ce6) | No | KMS-encrypted, `enforce_ssl=True`. `sns:Publish` for CloudWatch on this topic only, conditioned on `aws:SourceAccount` |
| IAM: trigger role `states:DescribeExecution` | `lib/step_functions_stack.py:303-322` (d52f37e) | No (new `baseline-comparison.md` §4 calls it scoped) | Limited to executions of this one state machine; the IAM5 suppression carries a reason and a regex limited to that ARN pattern |
| IAM: trigger role KMS grant for the DLQ | `lib/failure_alerting.py:208-219`; called at `lib/step_functions_stack.py:278` (d291ce6, d52f37e) | No | `kms:Decrypt`, `kms:GenerateDataKey` on the alerting key only |
| SSM parameter for the alert email | `lib/configuration.py:125,136,146` (e0aaed3); read at `lib/failure_alerting.py:159` (eb20051) | Yes, as a **coverage gap** in F4: Test/Prod have no recipient | No address in the repo, only the parameter name. Test/Prod `''` is a deliberate default. Alarms there fire to a topic with no subscriber, so it is not a regression (before the change there were no alarms at all) |
| Owner and expires-on tags | `lib/tagging.py:14-26,42-53,98-105`; `lib/configuration.py:115-116,126-128,137-138,147-148` (bf33d2e) | Yes, as **partly resolved** F18: INF untagged, expiry not acted on | Owner is a role name (`InsuranceLakePlatformEngineer`), not a person. Not deployed |
| Duplicate-event handling | `lib/state_machine_trigger/lambda_handler.py:85-130,269-287` (302e9ab) | No. Cited as a positive (F10, REL04-BP04). F35 concerns the unchanged `:288` | Treats `ExecutionAlreadyExists` as success only when the existing execution's bucket, `source_path` and `base_file_name` match; every other `ClientError` still raises |
| Replay script | `hackathon/demo/replay_dlq.py` (541a679) | Yes, as a gap: replay is manual (F19, F35; REL11-BP03, OPS06-BP02) | Deletes a message only after a non-error invoke (`:97-104`). Manual by design (Design decision 2) |
| `aws-cdk-lib<2.276.0` cap | `requirements.txt:3` (4525390) | Yes, noted under F27/PERF05-BP04 and in the trade-offs | A deliberate cap that keeps cdk-nag from flagging the Python 3.14 Lambdas. It will hold CDK updates back until removed. PERF05-BP04 status unchanged |
| `cdk-nag>=2,<3` cap | `requirements.txt:5` (9a84be1) | No | Keeps `NagSuppressions` available |

### Did the hackathon make anything worse?

**Nothing material, on the evidence.** No BP moved down because of a code change: every downward BP move is in Step 3's (b) bucket. Two small, honest caveats:

1. The `aws-cdk-lib<2.276.0` cap (4525390) is a new constraint on runtime currency (F27).
2. Adding the FAILED email (eb20051, not deployed) puts a human subscriber on a topic that has not enforced TLS since before 179c6c7 (F32). The gap is not new, but it now matters more.

Also worth saying: the new resources add a small fixed monthly cost (one KMS key, one queue, one topic, three alarms per environment) that `docs/overview_cost.md` does not list (new report, cross-pillar trade-offs, line 327).

## Step 5: Claims for the write-up

### Claims I can safely make

1. **F3 (High, REL05-BP04): resolved in code and proven in a live drill.** Failed `etl-trigger` events now go to an SSE-KMS, TLS-only SQS dead-letter queue with its own rotating key and an alarm on queue depth (`lib/failure_alerting.py:63-134`, d291ce6; wiring d52f37e). *Step 2 row F3.*
2. **In the Dev drill, the file was not lost.** The trigger failed 3 times, the S3 event landed in the DLQ, the alarm went to ALARM 6 minutes 4 seconds after the S3 event (16:50:23Z → 16:56:27Z UTC), the alert email arrived, and `replay_dlq.py` replayed the event and deleted the message only after success. The replayed execution succeeded (`hackathon/demo/after/README.md:22-33,41-65`). *Step 2 row F3.*
3. **The second review, run with the Agent Toolkit Well-Architected Review skill over all 261 BPs (run r2x7, code 08189ae), marks baseline F3 "Resolved".** It rates REL05-BP04 Partially Implemented / Medium, down from Partially Implemented / High. The remaining gap is timeouts (F12), which we did not attempt. *Step 2 row F3; Step 3 REL05-BP04 (a).*
4. **SEC04-BP02 moved from Not Implemented to Partially Implemented** because the workload now has alarms routed to an owned, encrypted alert topic. The DLQ alarm is live and drilled; the other two alarms are in code (3b5cec5). *Step 2 row F4; Step 3 SEC04-BP02 (a).*
5. **F4 (Medium) is partly resolved.** The DLQ alarm and its email are proven live. The state-machine-failed alarm, the trigger-errors alarm and the FAILED-only email on the pipeline notification topic are implemented in code (3b5cec5, eb20051) but not yet deployed or drilled. Test and Prod have no alert recipient by default. *Step 2 row F4.*
6. **Duplicate S3 deliveries are now handled idempotently**, so they cannot fill the DLQ or raise false alarms. The handler treats `ExecutionAlreadyExists` as success only when the existing execution was started for the same bucket, folder and file, and still raises on every other error (`lambda_handler.py:85-130,269-287`, 302e9ab). This is unit-tested in `test/test_state_machine_trigger.py:401,451` (302e9ab); it was not exercised in the live drill. *Step 4, added resources table.*
7. **F18 and F19 (Low) are partly resolved.** The ETL stacks now carry `owner` and `expires-on` tags in code (bf33d2e, not yet deployed). A "file landed, no table" playbook keyed by `execution_id` is in `docs/troubleshooting_missing_table.md` (f940281). *Step 2 rows F18, F19.*
8. **The other 23 baseline findings remain open**, including the two High security findings F1 and F2. F12 (timeouts) was in our scope only "if time allows" and was not attempted. *Step 2 totals.*
9. **The second review raised no security or configuration finding against the KMS key, dead-letter queue, alert topic, IAM statements or alarms the change added.** Its remarks on the change are coverage gaps: no Test/Prod recipient, and a manual replay. It cites the new key policy's confused-deputy conditions as the pattern the older data-lake key should follow (F8). Its only change-adjacent note is that the pre-existing notification topic, which will also carry the FAILED email, does not enforce TLS (F32, Low). *Step 4.*

### Claims I must NOT make

- **Overall score or count claims.** "The review score improved", "risk went down overall" or "High findings went down": the new report reads 3.3/5 vs 3.5 and 5 High vs 3. Equally, do not say "the score dropped because of our change". Both moves are reviewer variance (Step 3: 107 variance BPs, 73 changes worse, all on unchanged or added-to code).
- **"REL05-BP04 is now Implemented."** It is Partially Implemented / Medium.
- **"F4 is resolved", "failures now reach a person in every environment" or "Glue failures alarm".** Only Dev has a recipient. The SFN-failed and trigger-errors alarms and the FAILED email are not deployed or drilled. The bad-file drill (step 4 of the plan) has not been run.
- **"The FAILED email works" or "the SFN-failed alarm fires".** Not proven in AWS.
- **"Tags are applied in the account."** F18 is not deployed.
- **"F10 is partly resolved"**, even though the new report says so. Neither the purge-then-append nor the audit-after-start order changed (Step 2 row F10).
- **"F12 timeouts addressed"** or "REL05-BP05 improved".
- **Any (a) partial, (a) re-based or (b) BP change as an improvement:** for example COST08-BP02 → Implemented, REL11-BP04 → Implemented, SUS03-BP02 → Implemented, PERF04-BP06, REL11-BP05, COST05-BP03, PERF01-BP04, OPS07-BP01, REL12-BP04/05, REL08-BP03.
- **"The F19 playbook improved OPS05-BP01/02 or REL12-BP01."** The new review rated their risk higher (variance).
- **"The second review verified the live drill."** It read `hackathon/demo/after/README.md`; it had no AWS access.
- **"The review was independent and blind."** The reviewer was given the baseline and `HACKATHON.md`.
- **"Read proof was machine-verified" or "pages confirmed not truncated".** Both runs are agent-checked, and the new run's fetch tool reports no truncation flag.
- **"Duplicate handling was proven live."** Unit-tested only.
- **"The alarm always fires within 6 minutes."** That is one observed drill, not a measured SLO.
- **The new report's executive summary as a whole.** Its "What improved" paragraph (report line 38) lists the code-only alarms and FAILED email next to the drill, which reads as if all of them were proven live. Only the DLQ path was drilled.
