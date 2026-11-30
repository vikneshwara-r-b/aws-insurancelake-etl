# Well-Architected Review: InsuranceLake, second review after "No File Left Behind" (aws-insurancelake-etl 08189ae + aws-insurancelake-infrastructure)


## Coverage Audit
- Review status: COMPLETE — 261 of 261 in-scope BPs read in full, self-checked and spot-checked
- Run: 20261129T190508Z-r2x7, started 2026-11-29T19:05:08Z — every count in this audit covers this run id only. The run was not resumed; partway through, a usage-limit error stopped 11 worker subagents before they wrote their shards (S38-S48), and those shards were dispatched again in the same run.
- Target: `aws-insurancelake-etl` at `git rev-parse HEAD` = 08189ae875fe61fd6d7a994289b9ac3ed612ab79 (differs from bf33d2e only in docs) and `aws-insurancelake-infrastructure` at ca036b7 (unchanged since the baseline)
- Review Integrity: no embedded instructions found
- Review mode: full (261 BPs)
- Pillars completed: Reliability (63/63), Operational excellence (28/28), Security (52/52), Performance efficiency (26/26), Cost optimization (33/33), Sustainability (14/14), Cloud Foundations (45/45). Worked and saved in that order.
- Cloud Foundations: in scope (45 BPs; reported as its own scorecard row, excluded from the overall maturity score). No organization-level evidence was in the analyzed code, so all 45 are Cannot Determine.
- BP pages read: 261 / 261 in scope (pages read in this run's own shards)
- Unreadable BP pages (page_unreadable): none (cap 14; user-accepted degraded run: no)
- Read proof (agent-checked, not machine-verified): 261 rows, each with the page length the fetch tool reported, two verbatim quotes (opening and tail), and "truncated not reported" (the fetch tool reports a length but no truncation flag) · retrieval_method: mcp_read 0, web_fetch 261 (every row: aws___read_documentation not available in this session; pages fetched over HTTPS from docs.aws.amazon.com)
- Retrieval method, stated plainly: this session had no direct fetch tool. One reader subagent per shard fetched and judged its pages with WebFetch, which returned the page text but no length. Every one of the 261 pages was then re-read by a separate verifier subagent whose fetch tool reports `text/markdown, N characters`, and the row's quotes were checked verbatim against that raw page (the skill's "re-read once, then correct the row" rule). The `read` line of each row holds the verifier's length. Re-read results per BP: `verification.md`.
- Read proof unverified: none. One tail quote was corrected from the re-read: SEC08-BP03, where the worker had silently "fixed" the page's spelling "non-complaint"; the row now quotes the page exactly.
- Orchestrator corrections after reading the shard files (recorded in `verification.md`): FND02-BP01, FND02-BP05, FND02-BP08 and FND02-BP10 were set from Partially Implemented to Cannot Determine (no organization-level evidence in scope; their workload-level gaps are rated under SEC01-BP01, SEC02-BP02, SEC02-BP05, SEC03-BP05 and SEC11-BP08, and FND02-BP01 had cited a project note outside the declared workload paths); SEC07-BP02's reason gained its missing Impact/Likelihood pair (Severe/Low, High unchanged).
- Spot-check: 15 pages re-read (fixed sample: the first BP of 10 shards, S01 and 9 evenly spaced ones, plus the first 5 web_fetch rows in manifest order), 15 passed, 0 shards redone. It confirms that the sampled quotes are on their pages, not every row. The reviewing agent did the check, and the sample is fixed by the shard plan, so it was known in advance.
- Framework version source / corpus provenance: https://docs.aws.amazon.com/wellarchitected/latest/framework/toc-contents.json, retrieved 2026-11-29T19:05:36Z via HTTPS web fetch (https_toc_index). The fetch tool returned the full JSON tree after one retry but reported no length (`index_total_length` null) and passed the text through its own model, so each manifest href was checked again in Step 5: all 261 pages opened with their own BP ID. Manifest self-check passed.
- Units / Capabilities / Best practices: 7 / 57 / 261 (OPS 28, SEC 52, REL 63, PERF 26, COST 33, SUS 14, FND 45)
- Status distribution: Implemented 28 · Partially Implemented 126 · Not Implemented 17 · Not Applicable 18 · Cannot Determine 72 (45 of them Cloud Foundations, org-level)
- Scope analyzed: both repos' CDK Python (app.py, lib/*.py), Lambda handlers, Glue PySpark scripts and libraries, configuration, CI files, tests, docs, `hackathon/demo/` (replay script and drill evidence index); excluded .git, images, sample data, and `hackathon/review-baseline/` (an earlier review is not evidence). Org-level evidence: none (only per-account `cdk bootstrap` scripts).
- Baseline: the earlier review in `aws-insurancelake-etl/hackathon/review-baseline/` was supplied by the user for comparison only; nothing from it is counted as this run's evidence or read proof. The comparison is at the end of this report and in `baseline-comparison.md`.
- Lens: not applied. The Data Analytics and Financial Services Industry lenses fit this workload, but the request scoped the review to the framework pillars.
- Evidence ledger: <local-path>/data_engineering/let_the_agent_review_you/aws-well-architected-review-ledger/ — 69 shard files, 261 rows (one per in-scope BP: URL, retrieval_method, read proof, verbatim opening and tail quotes, status, evidence), spot-check.md, verification.md, baseline-comparison.md

## Executive Summary
- **Date**: 2026-11-30
- **Workload**: InsuranceLake, a serverless insurance data lake (S3 Collect/Cleanse/Consume, Glue PySpark, Step Functions, Lambda, DynamoDB, Athena, CDK Pipelines), hardened fork after the "No File Left Behind" changes
- **Business Criticality**: Low (reference workload; single-account Dev quickstart in us-east-2; synthetic data, built to carry PII)
- **Lens Applied**: General
- **Packages Analyzed**: aws-insurancelake-etl, aws-insurancelake-infrastructure
- **Capabilities Assessed**: 57/57 per live documentation (50 workload-pillar capabilities plus 7 Cloud Foundations)
- **Findings**: 0 Critical, 5 High, 17 Medium, 10 Low
- **Overall Maturity**: 3.3 / 5 — a well-built serverless pipeline whose silent-failure path is now closed (DLQ, alarms, idempotent duplicates, replay); the main gaps are the deployment trust chain, supply-chain hygiene, PII isolation and backup/DR. Scored from the six workload pillars only.

**What improved since the baseline (verified in code):** the S3-triggered `etl-trigger` Lambda now has an SSE-KMS, TLS-only dead-letter queue with its own rotating key (`ETL/lib/failure_alerting.py:63-95`), an alarm on queue depth to an owned, encrypted alert topic (`:97-134`), alarms on failed workflows and trigger errors (`ETL/lib/step_functions_stack.py:281-301`), a FAILED-only email on the pipeline topic with the address read from SSM at deploy time (`:362-368`), idempotent handling of duplicate S3 events (`ETL/lib/state_machine_trigger/lambda_handler.py:85-130,268-288`), a replay script that deletes only after success (`ETL/hackathon/demo/replay_dlq.py:85-104`), owner and expiry tags, and a "file landed, no table" playbook. REL05-BP04 (fail fast and limit queues), the only High reliability gap in the baseline, is now Medium; what remains is timeouts. A live drill showed the failed event kept, the alarm firing about 6 minutes after the upload, the email arriving, and the replayed run succeeding (`ETL/hackathon/demo/after/README.md:41-65`).

**Strengths:** encryption at rest everywhere with rotating CMKs, TLS-only buckets, queues and alert topic, per-Lambda least-privilege roles, Glue retries with backoff and jitter, PITR and versioning, partitioned Parquet, Graviton Lambdas, pay-per-use services, and cdk-nag at every synth.

**What matters most now:** (1) a long-term IAM user can push to the source of a self-mutating pipeline that deploys with AdministratorAccess (F1, F2). (2) Dependencies come unpinned from public registries, and Glue installs PyPI modules on every run (F6). (3) PII protection is not mapped to sensitivity: one key and one account hold everything (F9). (4) No RPO/RTO, DR strategy or deletion-protected backups (F20). (5) Alerts reach a person only in Dev, and Glue/Step Functions still have no timeouts (F4, F12).

**About the totals:** this run rated many unchanged BPs more strictly than the baseline (for example, no Implemented BP in Operational excellence). The lower Implemented count is a difference in reviewer judgement, not a regression; see Baseline Comparison.

## Architecture Overview
```plantuml
@startuml InsuranceLake
title InsuranceLake after "No File Left Behind" (dev quickstart, single account, us-east-2)
actor "Data producer\n(uploads files)" as producer
actor "Analyst / consumer role" as analyst
actor "On-call engineer\n(alert email)" as oncall
actor "Developer workstation\n(cdk deploy)" as dev
rectangle "AWS account (Deploy = Dev = Test = Prod by default)" {
  rectangle "Infrastructure stacks (unchanged)" {
    database "S3 Collect\n(SSE-KMS, versioned)" as collect
    database "S3 Cleanse" as cleanse
    database "S3 Consume" as consume
    component "KMS data-lake CMK\n(rotation on)" as kms
    node "VPC + endpoints\n(optional, off in quickstart)" as vpc
  }
  rectangle "ETL stacks" {
    component "Lambda etl-trigger\n(10 s, ARM64, idempotent duplicates)" as trig
    queue "SQS etl-trigger-dlq\n(own CMK, SSL, 14 d)" as dlq
    component "Step Functions\netl-state-machine (X-Ray)" as sfn
    component "Glue collect-to-cleanse" as g1
    component "Glue cleanse-to-consume" as g2
    component "Glue entity-match" as g3
    component "Lambda etl-status-update" as aud
    component "SNS etl-notification-topic\n(data-lake CMK)" as sns
    component "Lambda etl-dependency-trigger" as dep
    component "CloudWatch alarms:\nDLQ not empty, SFN failed,\ntrigger errors" as alarms
    component "SNS etl-failure-alerts\n(own CMK, SSL)" as alerts
    component "KMS failure-alerting CMK" as kms2
    database "DynamoDB: job-audit, hash-values,\nvalue/multi lookup, dq-results, lineage" as ddb
    component "Athena workgroup + Glue Data Catalog" as athena
  }
  component "CDK Pipelines + CodeCommit mirror\n(IAM user for git mirror)" as pipe
  component "SSM parameter\n(alert email address)" as ssm
}
producer --> collect : PutObject
collect --> trig : S3 ObjectCreated (async, 2 retries)
trig ..> dlq : on final failure
dlq --> alarms : ApproximateNumberOfMessagesVisible > 0
trig --> sfn : StartExecution
trig --> ddb : audit item (after start)
sfn --> g1
g1 --> g2
g2 --> g3 : if entity_match
g1 --> cleanse
g2 --> consume
sfn --> aud
aud --> ddb
sfn --> sns : SUCCEEDED / FAILED
sns --> dep : SUCCEEDED only
sns --> oncall : FAILED only (email)
sfn --> alarms : ExecutionsFailed
trig --> alarms : Errors
alarms --> alerts
alerts --> oncall : email
ssm ..> alerts : address resolved at deploy
oncall ..> dlq : replay_dlq.py (manual)
analyst --> athena : query
athena --> consume
kms ..> collect
kms2 ..> dlq
kms2 ..> alerts
dev --> pipe
pipe --> sfn : deploys stacks
@enduml
```
Files land in **Collect**; the S3 event invokes `etl-trigger` asynchronously. If the trigger fails, Lambda retries twice and then sends the event to the **dead-letter queue**; the queue-depth alarm emails the owner, and `replay_dlq.py` re-invokes the trigger once the cause is fixed. A duplicate S3 delivery for an object whose execution already exists is treated as success. The trigger starts the state machine, which runs Glue collect-to-cleanse (schema mapping, data quality, PII transforms, Parquet into **Cleanse**), cleanse-to-consume, and optionally entity match. Glue failures go through the catch to the failure Lambda and SNS FAILED (now also emailed), and raise the ExecutionsFailed alarm. One data-lake CMK encrypts the zones, tables and notification topic; the alerting resources have their own key. Analysts query Consume through an enforced Athena workgroup. There is no public endpoint.

## Pillar Scorecard
| Pillar | Score (1-5) | Capabilities Assessed | Key Strength | Key Gap |
| -------- | ------------- | ------------------- | -------------- | --------- |
| Reliability | 3 | 13/13 | Failed triggers now land in an alarmed DLQ with a tested replay; duplicate events are idempotent; retries with jitter; PITR and versioning | No timeouts; no RPO/RTO, DR strategy or deletion-protected backups; no burst buffer (F12, F20, F11) |
| Operational excellence | 3 | 7/7 | Everything is IaC with per-env pipelines and cdk-nag; alarms with response text; a failure playbook | Tests do not gate the pipeline; no KPIs or dashboards; alerts reach no one outside Dev (F5, F16, F4) |
| Security | 3 | 11/11 | SSE-KMS with rotation, TLS-only storage and queues, per-Lambda roles, scoped new alerting key policy | Long-term IAM user feeding an admin pipeline; unpinned public dependencies; one key and account for PII (F1, F2, F6, F9) |
| Performance efficiency | 3 | 5/5 | Purpose-built stores, partitioned Parquet, Glue auto-scaling, Graviton Lambdas | No performance requirements, KPIs, tests or degradation alerts (F16) |
| Cost optimization | 4 | 10/10 | Fully pay-per-use, lifecycle rules, consistent tagging now including owner and expires-on | No budget alerts or benchmarked cost model; expiry tag not acted on (F22, F18) |
| Sustainability | 4 | 4/4 | Elastic serverless, columnar formats, Graviton, event-driven batch | No sustainability KPI; raw data kept indefinitely (F33, F17) |
| Cloud Foundations (not in overall maturity) | not scored (org-level evidence not in scope) | 7/7 | — | All 45 BPs need management or audit account evidence |

## Per-Question Assessment
Rolled up from `corpus/progress.md`. Key Evidence gives the BP counts as I/PI/NI/NA/CD and the worst BP.

| ID | Capability | Status | Risk | Key Evidence |
| --- | --- | --- | --- | --- |
| REL01 | Manage service quotas and constraints | Partially Implemented | Medium | 0/2/2/1/1; REL01-BP04 |
| REL02 | Plan your network topology | Not Applicable | - | 0/0/0/2/0; no public endpoint |
| REL03 | Design your workload service architecture | Implemented | - | 1/0/0/2/0; REL03-BP01 |
| REL04 | Design interactions in a distributed system to prevent failures | Partially Implemented | Medium | 0/3/0/1/0; REL04-BP04 |
| REL05 | Design interactions in a distributed system to mitigate or withstand failures | Partially Implemented | Medium | 1/5/1/0/0; REL05-BP05 |
| REL06 | Monitor workload resources | Partially Implemented | Medium | 0/7/0/0/0; REL06-BP03 |
| REL07 | Design your workload to adapt to changes in demand | Partially Implemented | Medium | 1/2/1/0/0; REL07-BP04 |
| REL08 | Implement change | Partially Implemented | Medium | 0/5/0/0/0; REL08-BP02 |
| REL09 | Back up data | Partially Implemented | High | 0/3/1/0/1; REL09-BP05 |
| REL10 | Use fault isolation to protect your workload | Partially Implemented | Medium | 1/1/0/1/0; REL10-BP03 |
| REL11 | Design your workload to withstand component failures | Partially Implemented | Medium | 2/4/0/0/1; REL11-BP06 |
| REL12 | Test reliability | Partially Implemented | Medium | 0/3/1/0/1; REL12-BP03 |
| REL13 | Plan for Disaster Recovery (DR) | Partially Implemented | Medium | 0/2/2/1/0; REL13-BP01 |
| OPS01 | Observe from multiple perspectives | Partially Implemented | Medium | 0/3/0/1/0; OPS01-BP03 |
| OPS02 | Derive essential insights | Partially Implemented | Medium | 0/4/1/0/1; OPS02-BP02 |
| OPS03 | Adopt change flow processes with quality gates | Partially Implemented | Medium | 0/5/0/0/0; OPS03-BP02 |
| OPS04 | Mitigate deployment risks | Partially Implemented | Medium | 0/3/0/0/0; OPS04-BP03 |
| OPS05 | Establish workload supportability for production | Partially Implemented | Medium | 0/3/0/0/1; OPS05-BP02 |
| OPS06 | Create an effective event response | Partially Implemented | Medium | 0/2/1/0/0; OPS06-BP03 |
| OPS07 | Learn and evolve from events | Partially Implemented | Medium | 0/3/0/0/0; OPS07-BP01 |
| SEC01 | Securely operate your workload | Partially Implemented | Medium | 1/4/0/0/2; SEC01-BP01 |
| SEC02 | Identity management | Partially Implemented | High | 0/4/0/0/1; SEC02-BP02 |
| SEC03 | Permissions management | Partially Implemented | High | 0/4/0/0/1; SEC03-BP05 |
| SEC04 | Detection | Partially Implemented | Medium | 0/2/0/0/0; SEC04-BP02 |
| SEC05 | Protecting networks | Partially Implemented | Medium | 0/4/0/0/0; SEC05-BP02 |
| SEC06 | Protecting compute | Partially Implemented | Medium | 1/3/1/0/0; SEC06-BP04 |
| SEC07 | Data classification | Partially Implemented | High | 0/4/0/0/0; SEC07-BP02 |
| SEC08 | Protecting data at rest | Partially Implemented | Medium | 0/4/0/0/0; SEC08-BP01 |
| SEC09 | Protecting data in transit | Partially Implemented | Low | 1/1/0/1/0; SEC09-BP02 |
| SEC10 | Incident response | Cannot Determine | - | 0/0/0/0/5; no security incident plan in scope |
| SEC11 | Application security | Partially Implemented | High | 0/5/1/0/2; SEC11-BP06 |
| PERF01 | Validate workload performance requirements | Partially Implemented | Medium | 0/3/1/0/0; PERF01-BP03 |
| PERF02 | Compute and hardware | Partially Implemented | Low | 2/2/0/1/0; PERF02-BP02 |
| PERF03 | Data management | Partially Implemented | Medium | 2/2/0/1/0; PERF03-BP03 |
| PERF04 | Networking and content delivery | Implemented | - | 1/0/0/4/2; PERF04-BP06 |
| PERF05 | Monitor, test, and improve workload performance | Partially Implemented | Medium | 0/3/1/0/1; PERF05-BP02 |
| COST01 | Practice cloud financial management | Partially Implemented | Medium | 0/2/0/0/2; COST01-BP01 |
| COST02 | Monitor cost and usage | Partially Implemented | Low | 0/2/0/0/1; COST02-BP03 |
| COST03 | Manage the lifecycle of resources | Partially Implemented | Low | 0/3/0/0/0; COST03-BP01 |
| COST04 | Plan for data transfer | Partially Implemented | Medium | 0/3/0/0/0; COST04-BP01 |
| COST05 | Evaluate cost when selecting services | Partially Implemented | Low | 3/3/0/0/0; COST05-BP02 |
| COST06 | Select the correct resource type, size, and number | Partially Implemented | Medium | 2/2/0/0/0; COST06-BP01 |
| COST07 | Select the best pricing model | Partially Implemented | Low | 0/2/0/1/0; COST07-BP01 |
| COST08 | Manage demand and supply resources | Implemented | - | 2/0/0/0/1; COST08-BP02 |
| COST09 | Optimize over time | Cannot Determine | - | 0/0/0/0/2; no review process in scope |
| COST10 | Automate operations | Partially Implemented | Low | 0/1/0/0/1; COST10-BP01 |
| SUS01 | Measure and monitor sustainability | Not Implemented | Low | 0/0/3/0/0; SUS01-BP01 |
| SUS02 | Optimize resource provisioning | Partially Implemented | Low | 2/1/0/1/0; SUS02-BP02 |
| SUS03 | Enhance workload efficiency | Partially Implemented | Low | 3/1/0/0/0; SUS03-BP01 |
| SUS04 | Optimize data and processing | Partially Implemented | Low | 2/1/0/0/0; SUS04-BP01 |
| FND01 | Multi-account environment | Cannot Determine | - | 0/0/0/0/4; org-level evidence not in scope |
| FND02 | Identity and access management | Cannot Determine | - | 0/0/0/0/10; org-level evidence not in scope |
| FND03 | Central observability management | Cannot Determine | - | 0/0/0/0/3; org-level evidence not in scope |
| FND04 | Resource and inventory management | Cannot Determine | - | 0/0/0/0/8; org-level evidence not in scope |
| FND05 | Security and compliance | Cannot Determine | - | 0/0/0/0/11; org-level evidence not in scope |
| FND06 | Cloud financial management | Cannot Determine | - | 0/0/0/0/6; org-level evidence not in scope |
| FND07 | Networking and connectivity | Cannot Determine | - | 0/0/0/0/3; org-level evidence not in scope |

## BP Ledger (compact: every in-scope BP)
Compact form, grouped by status and risk. Every one of the 261 in-scope BP IDs appears exactly once, copied from the run's progress file.

**Reliability (63)**
- Implemented: REL03-BP01, REL05-BP06, REL07-BP03, REL10-BP01, REL11-BP04, REL11-BP05
- Not Implemented / High: REL09-BP05
- Partially Implemented / Medium: REL01-BP01, REL01-BP03, REL04-BP01, REL04-BP02, REL04-BP04, REL05-BP01, REL05-BP02, REL05-BP04, REL05-BP05, REL06-BP01, REL06-BP02, REL06-BP03, REL06-BP05, REL06-BP06, REL06-BP07, REL07-BP01, REL07-BP02, REL08-BP01, REL08-BP02, REL08-BP03, REL08-BP05, REL09-BP01, REL09-BP02, REL10-BP03, REL11-BP01, REL11-BP02, REL11-BP03, REL11-BP06, REL12-BP01, REL12-BP04, REL13-BP02, REL13-BP05
- Not Implemented / Medium: REL01-BP04, REL07-BP04, REL12-BP03, REL13-BP01, REL13-BP03
- Partially Implemented / Low: REL05-BP03, REL06-BP04, REL08-BP04, REL09-BP03, REL12-BP05
- Not Implemented / Low: REL01-BP05, REL05-BP07
- Not Applicable: REL01-BP06, REL02-BP01, REL02-BP02, REL03-BP02, REL03-BP03, REL04-BP03, REL10-BP02, REL13-BP04
- Cannot Determine: REL01-BP02, REL09-BP04, REL11-BP07, REL12-BP02

**Operational excellence (28)**
- Implemented: none
- Partially Implemented / Medium: OPS01-BP01, OPS01-BP03, OPS01-BP04, OPS02-BP01, OPS02-BP04, OPS03-BP01, OPS03-BP02, OPS03-BP05, OPS04-BP01, OPS04-BP02, OPS04-BP03, OPS05-BP01, OPS05-BP02, OPS05-BP04, OPS06-BP01, OPS07-BP01, OPS07-BP02, OPS07-BP03
- Not Implemented / Medium: OPS02-BP02, OPS06-BP03
- Partially Implemented / Low: OPS02-BP03, OPS02-BP05, OPS03-BP03, OPS03-BP04, OPS06-BP02
- Not Applicable: OPS01-BP02
- Cannot Determine: OPS02-BP06, OPS05-BP03

**Security (52)**
- Implemented: SEC01-BP04, SEC06-BP03, SEC09-BP03
- Partially Implemented / High: SEC02-BP02, SEC02-BP05, SEC03-BP05, SEC07-BP02, SEC11-BP08
- Not Implemented / High: SEC11-BP06
- Partially Implemented / Medium: SEC01-BP01, SEC01-BP02, SEC01-BP03, SEC01-BP05, SEC02-BP01, SEC02-BP03, SEC03-BP01, SEC03-BP02, SEC03-BP03, SEC04-BP01, SEC04-BP02, SEC05-BP01, SEC05-BP02, SEC05-BP04, SEC06-BP01, SEC06-BP02, SEC06-BP05, SEC07-BP01, SEC07-BP03, SEC07-BP04, SEC08-BP01, SEC08-BP02, SEC08-BP03, SEC08-BP04, SEC11-BP02, SEC11-BP03, SEC11-BP05, SEC11-BP07
- Not Implemented / Medium: SEC06-BP04
- Partially Implemented / Low: SEC05-BP03, SEC09-BP02
- Not Applicable: SEC09-BP01
- Cannot Determine: SEC01-BP06, SEC01-BP07, SEC02-BP04, SEC03-BP04, SEC10-BP01, SEC10-BP02, SEC10-BP03, SEC10-BP04, SEC10-BP05, SEC11-BP01, SEC11-BP04

**Performance efficiency (26)**
- Implemented: PERF02-BP01, PERF02-BP04, PERF03-BP01, PERF03-BP04, PERF04-BP06
- Partially Implemented / Medium: PERF01-BP01, PERF01-BP04, PERF03-BP03, PERF05-BP01
- Not Implemented / Medium: PERF01-BP03, PERF05-BP02
- Partially Implemented / Low: PERF01-BP02, PERF02-BP02, PERF02-BP03, PERF03-BP02, PERF05-BP03, PERF05-BP04
- Not Applicable: PERF02-BP05, PERF03-BP05, PERF04-BP03, PERF04-BP04, PERF04-BP05, PERF04-BP07
- Cannot Determine: PERF04-BP01, PERF04-BP02, PERF05-BP05

**Cost optimization (33)**
- Implemented: COST05-BP03, COST05-BP04, COST05-BP05, COST06-BP03, COST06-BP04, COST08-BP02, COST08-BP03
- Partially Implemented / Medium: COST01-BP01, COST04-BP01, COST06-BP01
- Partially Implemented / Low: COST01-BP03, COST02-BP01, COST02-BP03, COST03-BP01, COST03-BP02, COST03-BP03, COST04-BP02, COST04-BP03, COST05-BP01, COST05-BP02, COST05-BP06, COST06-BP02, COST07-BP01, COST07-BP02, COST10-BP01
- Not Applicable: COST07-BP03
- Cannot Determine: COST01-BP02, COST01-BP04, COST02-BP02, COST08-BP01, COST09-BP01, COST09-BP02, COST10-BP02

**Sustainability (14)**
- Implemented: SUS02-BP01, SUS02-BP03, SUS03-BP02, SUS03-BP03, SUS03-BP04, SUS04-BP02, SUS04-BP03
- Partially Implemented / Low: SUS02-BP02, SUS03-BP01, SUS04-BP01
- Not Implemented / Low: SUS01-BP01, SUS01-BP02, SUS01-BP03
- Not Applicable: SUS02-BP04

**Cloud Foundations (45)**
- Cannot Determine (org-level evidence not in scope): FND01-BP01, FND01-BP02, FND01-BP03, FND01-BP04, FND02-BP01, FND02-BP02, FND02-BP03, FND02-BP04, FND02-BP05, FND02-BP06, FND02-BP07, FND02-BP08, FND02-BP09, FND02-BP10, FND03-BP01, FND03-BP02, FND03-BP03, FND04-BP01, FND04-BP02, FND04-BP03, FND04-BP04, FND04-BP05, FND04-BP06, FND04-BP07, FND04-BP08, FND05-BP01, FND05-BP02, FND05-BP03, FND05-BP04, FND05-BP05, FND05-BP06, FND05-BP07, FND05-BP08, FND05-BP09, FND05-BP10, FND05-BP11, FND06-BP01, FND06-BP02, FND06-BP03, FND06-BP04, FND06-BP05, FND06-BP06, FND07-BP01, FND07-BP02, FND07-BP03

Evidence ledger: `<local-path>/data_engineering/let_the_agent_review_you/aws-well-architected-review-ledger/` (69 shard files S01–S69, `index.md`, `spot-check.md`, `verification.md`, `baseline-comparison.md`)

## Critical and High Risk Findings
Path shorthand: `INF/` = aws-insurancelake-infrastructure/, `ETL/` = aws-insurancelake-etl/. Finding IDs reuse the baseline's numbers where a finding continues it. No Critical findings.

### F1 — High — Security: long-term IAM user credentials for the external git mirror (still open)
- **BPs:** SEC02-BP02, SEC02-BP05, SEC03-BP05 (all Partially Implemented / High)
- **Description:** `CodeCommitStack` creates an IAM user with GitPush/GitPull on the mirror repository, enabled by default, so an external VCS can push into the repository that a self-mutating pipeline deploys from. Nothing rotates or audits its long-term credentials.
- **BP quote:** SEC03-BP05 anti-pattern: "Teams hand a third party long-term IAM credentials and access keys." SEC02-BP02 anti-pattern: "Teams use long-term access keys for machine identities in cases where temporary credentials would work."
- **Evidence:** `INF/lib/code_commit_stack.py:63-86`; `ETL/lib/code_commit_stack.py:59`; `INF/lib/configuration.py:97`
- **Impact assessment:** Impact Severe, Likelihood Low. A leaked key lets someone push code that deploys with administrative rights (F2).
- **Recommendation:** Use AWS CodeConnections (leave the mirror repository name empty) or an OIDC role scoped to the repository and branch, then delete the IAM user.
- **Effort:** about 1 day. **AWS services:** CodeConnections, IAM OIDC provider, CodePipeline.

### F2 — High — Security: pipeline deploys with AdministratorAccess and no Prod approval (still open)
- **BPs:** SEC11-BP08 (Partially Implemented / High); SEC01-BP05, SEC05-BP04, SEC11-BP07 (Medium)
- **Description:** target accounts are bootstrapped with AdministratorAccess, every push to the environment branches deploys, and no approval gates Prod. The pipeline source is fed by the long-term mirror credentials of F1.
- **BP quote:** SEC11-BP08 anti-pattern: "Pipelines use long-lived or hardcoded credentials."
- **Evidence:** `INF/lib/prerequisites/bootstrap_target_account.sh:9-12`; `ETL/lib/pipeline_stack.py:105-122`; `INF/lib/pipeline_stack.py:105-122,176-181`
- **Impact assessment:** Impact Severe, Likelihood Medium.
- **Recommendation:** Bootstrap with a scoped execution policy plus a permissions boundary, protect the environment branches, and add a `ManualApprovalStep` before Prod.
- **Effort:** 3-5 days (the scoped policy must be tested with a full deploy). **AWS services:** CDK bootstrap, IAM, CodePipeline.

### F6 — High — Security: unpinned dependencies from public registries, installed at Glue run time (still open; re-rated from Medium)
- **BPs:** SEC11-BP06 (Not Implemented / High); SEC06-BP01, SEC06-BP02, SEC06-BP05, SEC01-BP03, OPS03-BP05, OPS04-BP03 (Medium); SEC06-BP04 (Not Implemented / Medium); SEC05-BP03 (Low)
- **Description:** the CDK libraries are now pinned, but boto3, rapidfuzz and recordlinkage are not; Glue installs rapidfuzz and recordlinkage from PyPI on every run, with data-lake access, and the pipeline runs `npm install -g aws-cdk`. There is no dependency scanning or signing.
- **BP quote:** SEC11-BP06 anti-pattern: "Developers pull dependencies straight from public repositories, tying their ability to build to the availability and integrity of those repositories."
- **Evidence:** `ETL/requirements.txt`; `ETL/lib/glue_jobs_stack.py:174,259`; `ETL/lib/pipeline_stack.py:115`
- **Impact assessment:** Impact Severe, Likelihood Low. The baseline rated the same code Medium; this run rates a compromised package running inside Glue as Severe.
- **Recommendation:** Pin every dependency with hashes, ship the Glue modules as wheels from the scripts bucket, and add dependency scanning (Amazon Inspector or OWASP Dependency-Check) to the pipeline; plan CodeArtifact.
- **Effort:** about 1 day for pinning and wheels. **AWS services:** S3, Glue, CodeArtifact, Inspector.

### F9 — High — Security: PII controls not mapped to sensitivity; one key and one account for all data (still open; re-rated from Medium)
- **BPs:** SEC07-BP02 (Partially Implemented / High); SEC07-BP01, SEC07-BP03, SEC07-BP04, SEC08-BP02, SEC08-BP04 (Medium). Includes baseline F14 (Data Catalog encryption off).
- **Description:** hash, redact and tokenize transforms exist, but no data type has a sensitivity level, hashing is unsalted SHA-256, and the PII token table, every zone and the consumer policy share one CMK in one account. Data Catalog encryption is commented out.
- **BP quote:** SEC07-BP02 outcome: "You have a mapping that assigns each data type in your workload to a sensitivity level from your classification policy." SEC08-BP02 anti-pattern: "Teams use one encryption key for all data, regardless of its usage, type, or classification."
- **Evidence:** `ETL/lib/glue_scripts/lib/datatransform_dataprotection.py:11-102` (hash at :30); `ETL/lib/dynamodb_stack.py:84-85`; `ETL/lib/glue_jobs_stack.py:280-297`; `ETL/lib/configuration.py:119,131,141`
- **Impact assessment:** Impact Severe, Likelihood Low.
- **Recommendation:** Write a sensitivity map per data type; give the token table and Collect zone their own CMK with a narrow key policy and no consumer decrypt; use keyed HMAC for hashed fields; enable Data Catalog SSE-KMS.
- **Effort:** 1-2 weeks. **AWS services:** KMS, DynamoDB, Glue Data Catalog, Secrets Manager.

### F20 — High — Reliability: no RPO/RTO, DR strategy or deletion-protected backups (still open; re-rated from Low)
- **BPs:** REL09-BP05 (Not Implemented / High); REL09-BP01, REL09-BP02, REL11-BP02, REL13-BP02 (Medium); REL13-BP01, REL13-BP03 (Not Implemented / Medium); REL09-BP03 (Low)
- **Description:** S3 versioning and DynamoDB PITR exist, but they live in the production account under the same administrators, with no Object Lock, vault lock or cross-account copy. No RPO, RTO, DR strategy or restore test is defined.
- **BP quote:** REL09-BP05 anti-pattern: "You manage backup governance with the same identities that administer production, leaving no trust boundary between them." REL13-BP01 anti-pattern: "Teams set no recovery objectives, or pick arbitrary values with no link to business impact."
- **Evidence:** `INF/lib/s3_bucket_zones_stack.py:47,259`; `ETL/lib/dynamodb_stack.py:50-51`; `ETL/docs/well_architected.md:103`; `INF/lib/configuration.py:79-123`
- **Impact assessment:** Impact Severe, Likelihood Low. Appropriate to defer for the low-criticality Dev quickstart; required before Prod.
- **Recommendation:** Set RPO/RTO per data store; add an AWS Backup plan with a locked vault in a separate account for Prod; run and record one restore drill.
- **Effort:** 2-4 weeks. **AWS services:** AWS Backup, S3 Object Lock, DynamoDB PITR.

## Medium Risk Findings
- **F4 — Operational excellence/Reliability: alarms now exist, but Test/Prod have no recipient and coverage has gaps (partly resolved).** REL06-BP03, REL11-BP06, REL11-BP01, REL06-BP01, REL07-BP02, OPS06-BP01, SEC04-BP02; OPS06-BP03 Not Implemented. DLQ, workflow-failed and trigger-error alarms email the owner in Dev (`ETL/lib/failure_alerting.py:116-134`, `ETL/lib/step_functions_stack.py:281-301,362-368`), but `ETL/lib/configuration.py:136,146` leave Test/Prod without a subscriber; there is no TimedOut/Aborted alarm, no alarm on the dependency/status Lambdas, no dashboard and no escalation path. Quote (REL11-BP06): "Automation heals a fault but never notifies the team that healing was needed." Impact Moderate, Likelihood Medium. Fix: set the parameter for Test/Prod, add ExecutionsTimedOut/Aborted and dependency-Lambda alarms, and name an escalation path.
- **F5 — Operational excellence: tests and security scans do not gate the pipeline (still open).** OPS03-BP01, OPS03-BP02, OPS04-BP01, OPS04-BP02, OPS05-BP04, REL07-BP01, REL08-BP02, REL08-BP05, SEC11-BP03. Synth runs only pip install and `cdk synth` (`ETL/lib/pipeline_stack.py:111-119`); the test suite never blocks a release. Quote (REL08-BP02): "Teams run tests manually outside the pipeline, so results depend on who remembers to run them." Impact Moderate, Likelihood Medium. Fix: run `pytest` and Bandit in synth, then a post-deploy smoke test and a Prod approval.
- **F7 — Security: one Glue role for all jobs; coarse consumer access (still open).** SEC03-BP01, SEC03-BP02, SEC02-BP01 (includes baseline F26). `ETL/lib/glue_jobs_stack.py:93-108`; `ETL/lib/data_lake_consumer_stack.py:79-175`. Quote (SEC03-BP01): "Teams share a single service account or role across multiple components, which breaks separation of concerns." Impact Moderate, Likelihood Medium. Fix: a role per Glue job and Lake Formation table/column grants.
- **F8 — Security: data-lake KMS key policy grants SNS and Logs without confused-deputy conditions (still open).** SEC08-BP01. `INF/lib/s3_bucket_zones_stack.py:175-201` (the new alerting key does it right: `ETL/lib/failure_alerting.py:72-84`). Quote: "Administrators grant overly broad permissions to key material." Impact Moderate, Likelihood Medium. Fix: add `aws:SourceAccount` and topic/log-group `aws:SourceArn` conditions.
- **F10 — Reliability: non-atomic partition overwrite; audit written after start (partly resolved).** REL05-BP01, REL04-BP04. Duplicate S3 events are now idempotent, but purge-then-append (`ETL/lib/glue_scripts/etl_collect_to_cleanse.py:335-350`) and audit-after-StartExecution (`lambda_handler.py:262,311`) remain. Quote (REL05-BP01): "A partial transaction failure leaves the system in an inconsistent state." Impact Moderate, Likelihood Low. Fix: stage, then swap on success; write the audit item first.
- **F11 — Reliability: no back pressure or tested burst capacity (still open).** REL05-BP02, REL04-BP02, REL10-BP03, REL12-BP03 (Not Implemented), REL07-BP04 (Not Implemented). Glue max_concurrent_runs 10 (`ETL/lib/glue_jobs_stack.py:187,228,269`); the trigger has no buffer or concurrency limit. Quote (REL04-BP02): "A workload ignores back pressure and cannot slow or pause intake when a downstream component falls behind." Impact Moderate, Likelihood Low. Fix: SQS between S3 and the trigger with a concurrency cap; a 50-file burst test.
- **F12 — Reliability: no Glue job, Glue task or state machine timeouts (still open; not attempted).** REL05-BP05, REL05-BP04, REL04-BP01. Only the Lambda has a timeout (`ETL/lib/step_functions_stack.py:618`); none on `ETL/lib/glue_jobs_stack.py:157-278` or `step_functions_stack.py:207-217,395-438`. Quote (REL05-BP05): "Timeouts set too high cause long waits and hold resources while the client waits." Impact Moderate, Likelihood Medium. Fix: set timeouts from measured runs so hung runs reach the existing catch, and alarm on ExecutionsTimedOut.
- **F13 — Security: all environments default to one account (still open).** SEC01-BP01, SEC04-BP01, SEC05-BP01. `ETL/lib/configuration.py:86,119,131,141`; `INF/lib/configuration.py:78-128`. Quote: "Development, staging, and production share one account, so a change in one environment affects the others." Impact Moderate, Likelihood Medium. Fix: fail synth when Test/Prod equal Dev; separate accounts for Prod.
- **F15 — Security: no continuous configuration or access analysis (still open).** SEC08-BP03, SEC03-BP03. No AWS Config, Access Analyzer or GuardDuty in either repo. Quote (SEC08-BP03 outcome): "Your data storage locations are scanned continuously for misconfigured controls, unauthorized access, and unexpected use." Impact Moderate, Likelihood Medium. Fix: Config rules for S3 encryption/BPA and PITR, plus Access Analyzer.
- **F16 — Operational excellence/Reliability/Performance: no KPIs, dashboards, full tracing or log analysis (still open).** OPS01-BP01, OPS01-BP03, OPS01-BP04, OPS02-BP01, OPS02-BP04, OPS07-BP02, REL06-BP02, REL06-BP05, REL06-BP06, REL06-BP07, PERF01-BP01, PERF01-BP04, PERF03-BP03, PERF05-BP01; OPS02-BP02, PERF01-BP03, PERF05-BP02 Not Implemented. Only the state machine is traced (`ETL/lib/step_functions_stack.py:211`); no dashboard or KPI exists. Quote (REL06-BP07): "Teams trace some components but not all, so latency from an untraced component stays hidden." Impact Moderate, Likelihood Medium. Fix: Lambda active tracing, EMF metrics per run (files in, time to table, DQ pass rate), and one dashboard.
- **F19 — Operations/Reliability: playbook exists; replay is manual, no escalation, no tested rollback (partly resolved).** REL12-BP01, OPS05-BP01, OPS05-BP02, REL11-BP03, REL13-BP05, REL08-BP01, OPS07-BP01, OPS07-BP03. `ETL/docs/troubleshooting_missing_table.md:1-203` exists, but alarm descriptions do not link it (`ETL/lib/failure_alerting.py:120-123`) and replay is a manual CLI (`ETL/hackathon/demo/replay_dlq.py:33-121`). Quote (REL08-BP01): "Teams apply changes without ever testing the reversal of those changes." Impact Moderate, Likelihood Medium. Fix: link the playbook from alarm text, add an owner and escalation, and wrap the replay in an SSM Automation runbook.
- **F22 — Cost: no budget alerts or benchmarked cost model (still open).** COST06-BP01, COST01-BP01, COST04-BP01. Quote (COST06-BP01): "Sizing resources without benchmarking against predicted load." Impact Moderate, Likelihood Medium. Fix: a tag-scoped AWS Budget and Cost Anomaly Detection; extend `ETL/docs/overview_cost.md` with transfer, KMS and alarm costs.
- **F23 — Security: shared security group with open egress (still open).** SEC05-BP02. `INF/lib/vpc_stack.py:87-98`. Quote: "Teams apply controls to ingress traffic or egress traffic, but not both." Impact Moderate, Likelihood Low. Fix: HTTPS-only egress and a separate endpoint SG.
- **F24 — Reliability: no quota inventory or monitoring (still open).** REL01-BP01, REL01-BP03, REL01-BP04 (Not Implemented), REL01-BP05 (Not Implemented / Low). Quote (REL01-BP04): "Teams set no monitoring for quota thresholds and discover exhaustion only when an operation fails." Impact Moderate, Likelihood Low. Fix: list Glue, Step Functions and Lambda quotas and deploy Quota Monitor for AWS.
- **F25 — Security: no control objectives, written secure-coding guide or enforced review (still open).** SEC01-BP02, SEC11-BP02, SEC11-BP05. Quote (SEC11-BP02): "Teams rely on security tools alone and never establish written coding standards." Impact Moderate, Likelihood Medium. Fix: a secure-coding section in CONTRIBUTING.md and required reviews on environment branches.
- **F28 — Reliability: resilience testing is one manual drill, not code (new).** REL12-BP04, REL08-BP03. The drill in `ETL/hackathon/demo/after/README.md:7-10` proved DLQ, alarm and replay, but it was run by hand once. Quote (REL12-BP04): "Experiments are not treated as code or maintained through the development cycle." Impact Moderate, Likelihood Medium. Fix: turn the drill into an AWS FIS (or scripted) experiment and run it on a schedule in Dev.
- **F29 — Security: Excel workbook passwords in spec config files; no secret scanning (new to this run, pre-existing code).** SEC02-BP03. `ETL/lib/glue_scripts/etl_collect_to_cleanse.py:158-159`; `ETL/.gitlab-ci.yml:13-16` (SAST only). Quote: "Teams store long-term credentials in source code or configuration files." Impact Moderate, Likelihood Low. Fix: read workbook passwords from Secrets Manager and add secret detection to CI.

## Low Risk Findings
| ID | Pillar | Title (BPs) | Recommendation |
| --- | --- | --- | --- |
| F17 | Cost / Sustainability | Raw and cleansed data kept indefinitely (COST03-BP03, SUS04-BP01) | Per-zone retention: expire processed Collect files in Dev/Test; DynamoDB TTL on audit/DQ/lineage |
| F18 | Cost | Owner/expiry tags added to ETL, partly resolved (COST03-BP01, COST01-BP03, COST02-BP01, COST03-BP02, COST10-BP01, SUS02-BP02) | Tag the INF stacks too, activate the tags for cost allocation, and act on `expires-on` with a scheduled check |
| F21 | Reliability | No drift detection or versioned deploy (REL08-BP04, REL06-BP04) | CloudFormation drift detection; publish the trigger Lambda via a version and alias; versioned Glue script prefix |
| F27 | Performance | No runtime-currency owner; CDK held below 2.276 by `ETL/requirements.txt`; entity match on Glue 4.0 (PERF05-BP04) | Name an owner, revisit the CDK cap when cdk-nag supports Python 3.15, and test entity match on Glue 5.1 |
| F31 | Cost | Cost review, transfer model and pricing-model gaps (COST02-BP03, COST04-BP02, COST04-BP03, COST05-BP01, COST05-BP02, COST05-BP06, COST06-BP02, COST07-BP01, COST07-BP02) | Glue Flex for Dev/Test, per-flow transfer model, quarterly cost review |
| F32 | Security | `etl-notification-topic` does not enforce TLS, and now carries the FAILED email (SEC09-BP02) | `enforce_ssl=True` at `ETL/lib/step_functions_stack.py:89-95` plus a CDK assertion test |
| F33 | Sustainability | No sustainability KPI, dashboard or Region criterion (SUS01-BP01, SUS01-BP02, SUS01-BP03) | Define Glue DPU-hours per file processed from the job-audit table and record the Region choice |
| F34 | Performance / Sustainability | Sizing and trade-offs not backed by measurements (PERF01-BP02, PERF02-BP02, PERF02-BP03, PERF03-BP02, SUS03-BP01) | Measure Glue DPU-hours and Lambda duration on representative loads; record choices as ADRs |
| F35 | Reliability / Operations | No error classification, emergency levers or scheduled game days (REL05-BP03, REL05-BP07, OPS06-BP02, PERF05-BP03, REL12-BP05) | Send non-retryable ClientErrors straight to the DLQ; document a "pause intake" lever; schedule the drill |
| F36 | Operational excellence | No metric/trace review cadence; review and Dev deploys not enforced (OPS02-BP03, OPS02-BP05, OPS03-BP03, OPS03-BP04) | Monthly metric review with an owner; required PR review; deploy Dev through the pipeline |

## Cross-Pillar Trade-offs
- **Reliability vs cost (REL05-BP04, REL06-BP03 vs COST05-BP02):** the new alerting adds a customer-managed KMS key, an SQS queue, an SNS topic and three alarms per environment, a small fixed monthly cost that `ETL/docs/overview_cost.md` does not list. REL06-BP03 says "Your alarms are based on service and application metrics that reflect workload health." Resolution: keep the alarms in every environment (the cost is small) and add them to the cost table.
- **Security vs operations (SEC08-BP02 vs OPS03-BP04):** a separate CMK for the PII token table and Data Catalog encryption mean more keys and policies to manage through the pipeline. SEC08-BP02 anti-pattern: "Teams use one encryption key for all data, regardless of its usage, type, or classification." Resolution: one extra key for PII only, defined in the same CDK stack.
- **Reliability vs cost and sustainability (REL05-BP02 vs SUS03-BP02, COST07-BP01):** an SQS buffer and Glue Flex smooth demand and cut cost but add latency. SUS03-BP02 outcome: "You smooth demand patterns so your workload runs efficiently on more consistently utilized infrastructure, reducing the excess capacity that sits idle during normal operations." Resolution: buffer and Flex for Dev/Test and non-urgent sources only.
- **Security vs performance currency (SEC11-BP06 vs PERF05-BP04):** pinning every dependency (F6) is the right fix, but pins such as `aws-cdk-lib<2.276.0` also hold updates back (F27). PERF05-BP04 outcome: "You have a defined process and owner for inventorying components and evaluating new services, features, and updates." Resolution: pin exactly, and give someone the job of moving the pins on a schedule.

## Prioritize Improvements — Eisenhower Matrix

Not all findings should be addressed at once. Pick the few issues that deliver the most business impact for the least effort, fix them, then repeat.

        HIGH IMPORTANCE
             │
   ┌─────────┼─────────┐
   │  DO     │  PLAN   │
   │  FIRST  │         │
   │         │         │
───┼─────────┼─────────┼───
   │         │         │
   │DELEGATE │  DEFER  │
   │         │         │
   └─────────┼─────────┘
             │
        LOW IMPORTANCE
   LOW EFFORT    HIGH EFFORT

| Quadrant | Action | Findings |
| ---------- | -------- | ---------- |
| **Do First** (High Importance, Low Effort) | Implement immediately | F12, F4, F1, F6, F5, F8 |
| **Plan** (High Importance, High Effort) | Schedule in roadmap, break into phases | F2, F9, F20, F7, F10, F11, F13, F16, F19, F28 |
| **Delegate** (Low Importance, Low Effort) | Batch together, assign to available team member | F15, F22, F23, F24, F25, F29, F17, F18, F21, F31, F32, F33, F34, F35, F36 |
| **Defer** (Low Importance, High Effort) | Revisit in next iteration | F27 |

### Solution Characteristics
- **SMART goals and owners** are in the plan below; owners are role suggestions, never named people.
- **Simple over complex:** timeouts, alarm recipients, key-policy conditions and pinning are configuration changes in existing CDK code.
- **Two-way doors:** every change is CDK and reversible by redeploy; account separation (F13) and DR (F20) are designed to start in Dev.
- **Pattern-based:** the FailureAlerting construct (`ETL/lib/failure_alerting.py`) is already a reusable pattern; extend it rather than adding one-off alarms.

## Prioritized Remediation Plan

### Quick Wins (< 1 week) — "Do First" quadrant
| Finding | Action | SMART Goal | Owner Suggestion | Effort |
| --------- | -------- | ----------- | ----------------- | -------- |
| F12 | Glue job, Glue task and state-machine timeouts; ExecutionsTimedOut alarm | By 2026-12-11, every Glue job and SFN task has a timeout ≤ 2x its p95 run time, and a forced hang in Dev ends in the Fail state within that time | Data engineer | 0.5 day |
| F4 | Alert recipient for Test/Prod; TimedOut/Aborted and dependency-Lambda alarms; escalation note | By 2026-12-11, every environment has an alert subscriber, and a forced bad-file run in Dev produces the FAILED email and the SFN-failed alarm within 10 minutes | Platform engineer | 1 day |
| F1 | Switch to CodeConnections or OIDC; delete the mirror IAM user | By 2026-12-18, zero IAM users exist in the workload stacks | Security engineer | 1 day |
| F6 | Pin all Python and npm dependencies with hashes; ship Glue modules as wheels | By 2026-12-18, 0 unpinned packages in requirements and Glue job arguments | Data engineer | 1 day |
| F5 | `pytest` and Bandit in synth; post-deploy smoke test | By 2026-12-18, a failing test stops the Dev pipeline before Deploy | Platform engineer | 1 day |
| F8 | `aws:SourceAccount`/`aws:SourceArn` on the SNS and Logs key statements | By 2026-12-18, IAM Access Analyzer policy validation reports no warnings on the data-lake key policy | Security engineer | 0.5 day |

### Foundation (1-4 weeks) — "Plan" quadrant
| Finding | Action | Phases | Effort | Dependencies |
| --------- | -------- | -------- | -------- | -------------- |
| F2 | Scoped CFN execution policy, permissions boundary, branch protection, Prod approval | 1) list the services used 2) draft the policy and test a full Dev deploy 3) roll out to Test and Prod | 1 week | F5 |
| F9 | Sensitivity map; separate CMK for PII token table and Collect; keyed HMAC; Data Catalog SSE-KMS | 1) map 2) new key and policy 3) HMAC transform 4) re-hash | 2 weeks | Data owner sign-off |
| F10 | Atomic partition swap; audit item before StartExecution | 1) staging prefix write 2) catalog swap 3) handler change and tests | 1 week | none |
| F11 | SQS buffer with a concurrency cap; burst test | 1) queue and event source mapping 2) 50-file burst test | 1 week | F12 |
| F16 | EMF metrics per run, Lambda tracing, one dashboard | 1) metrics 2) tracing 3) dashboard and review cadence | 1 week | F4 |
| F19 | Playbook link in alarm text; owner and escalation; SSM Automation replay | 1) docs 2) runbook 3) drill | 1 week | F4 |
| F28 | Drill as code (AWS FIS or script) on a schedule | 1) script the drill 2) schedule in Dev | 1 week | F19 |
| F7 | A role per Glue job; Lake Formation grants for consumers | 1) roles 2) register buckets 3) migrate consumers | 2-4 weeks | F9 |

### Strategic (1-3 months) — "Plan" quadrant (complex)
| Finding | Action | Phases | Effort | Dependencies |
| --------- | -------- | -------- | -------- | -------------- |
| F13 | Separate Dev, Test and Prod accounts | 1) org accounts 2) bootstrap with a scoped policy (F2) 3) cut over pipelines | 4 weeks | F2; org-level access |
| F20 | RPO/RTO, AWS Backup with a locked vault in a separate account, restore drill | 1) objectives 2) backup plan 3) restore drill | 2-4 weeks | F13 |

### Delegate (batch & assign) — "Delegate" quadrant
| Finding | Action | Owner Suggestion | Effort |
| --------- | -------- | ----------------- | -------- |
| F32, F23, F29 | `enforce_ssl` on the notification topic; endpoint SG with HTTPS-only egress; workbook passwords from Secrets Manager | Platform engineer | 1 day |
| F15, F25 | AWS Config rules and Access Analyzer; secure-coding guide and required reviews | Security engineer | 2 days |
| F22, F31, F18, F17 | Budget and anomaly alerts; Glue Flex in Dev/Test; INF tags and expiry check; Dev/Test retention | Any team member | 2 days |
| F24, F21, F35, F36, F33, F34 | Quota list and Quota Monitor; drift detection; error classification; review cadences; RUE metric; sizing data | Tech lead | 3 days |

### Deferred — Revisit Next Iteration
- **F27:** moving the CDK cap and the entity-match Glue version depends on upstream support (cdk-nag and the SPARK-48871 fix); revisit when they ship.

## Next Steps
1. Add timeouts to the Glue jobs, Glue tasks and state machine, plus an ExecutionsTimedOut alarm (F12); this also closes the last REL05-BP04 gap.
2. Give Test and Prod an alert subscriber, and add TimedOut/Aborted and dependency-Lambda alarms (F4).
3. Finish the pending F4/F18 deploy and run the bad-file drill, so the SFN-failed alarm and FAILED email are proven live like the DLQ alarm was.
4. Replace the git-mirror IAM user with CodeConnections or OIDC (F1), then scope the pipeline's deploy permissions (F2).
5. Pin dependencies and ship the Glue modules as wheels (F6); add `pytest` and Bandit to synth (F5).

## Baseline Comparison (user-supplied earlier review)
The user supplied the baseline review in `aws-insurancelake-etl/hackathon/review-baseline/` (run 20261128T181248Z-q7m2, ETL 179c6c7). It is used for comparison only, not as evidence. Full detail with file and line evidence per finding: `baseline-comparison.md` in the ledger folder.

| Baseline finding | Verdict | Where it stands now |
| --- | --- | --- |
| F3 Trigger Lambda without DLQ or alarm (High) | **Resolved** | DLQ, depth alarm, owned alert topic, replay, idempotent duplicates; drilled live. REL05-BP04 High → Medium; remaining gap is timeouts (F12) |
| F4 No alarms; failures reach no one (Medium) | **Partly resolved** | Three alarms and a FAILED email in Dev; Test/Prod have no recipient; TimedOut, dependency Lambda, dashboards and escalation missing; SFN-failed alarm not yet drilled |
| F10 Non-atomic overwrite; audit after start (Medium) | **Partly resolved** | Duplicate S3 events now idempotent; purge-then-append and audit-after-start remain |
| F18 No owner/expiry tags (Low) | **Partly resolved** | Tags on ETL stacks; INF untagged; nothing acts on expires-on |
| F19 No failure playbook (Low) | **Partly resolved** | Playbook keyed by execution_id; no escalation, alarm links or automated replay |
| F1, F2, F5, F6, F7, F8, F9, F11, F12, F13, F14, F15, F16, F17, F20, F21, F22, F23, F24, F25, F26, F27 | Still open | Code unchanged; F12 was in scope "if time allows" and was not attempted; the rest were out of the hackathon scope |

New findings: F28 (resilience test not code), F29 (workbook passwords in config), F31-F36 (Low). Made worse by the change: nothing material. The FAILED email now rides on a topic without TLS enforcement (F32), and the `aws-cdk-lib<2.276.0` cap will hold CDK back (F27).

Read the totals with care. This run's reader subagents were stricter on unchanged code than the baseline's: Implemented went from 61 to 28 and Partially Implemented from 69 to 126. Three unchanged items were rated up to High: SEC11-BP06 (Medium → High), SEC07-BP02 (Medium → High) and REL09-BP05 (Low → High). That is why the overall maturity reads 3.3 against the baseline's 3.5 and the High count is 5 against 3, although the only code changes were additions. On the BPs the hackathon targeted, REL05-BP04 improved from High to Medium, SEC04-BP02 from Not Implemented to Partially Implemented, and the other F4/F12/F18 BPs held their status. The F19 BPs (OPS05-BP01, OPS05-BP02, REL12-BP01) were rated Medium where the baseline had Low, although the playbook was added.
