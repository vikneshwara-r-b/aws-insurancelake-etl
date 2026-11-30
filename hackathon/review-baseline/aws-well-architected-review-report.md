# Well-Architected Review: InsuranceLake (aws-insurancelake-infrastructure + aws-insurancelake-etl)


## Coverage Audit
- Review status: COMPLETE — 261 of 261 in-scope BPs read in full, self-checked and spot-checked
- Run: 20261128T181248Z-q7m2, started 2026-11-28T18:12:48Z — every count in this audit covers this run id only
- Review Integrity: no embedded instructions found
- Review mode: full (261 BPs)
- Cloud Foundations: in scope (45 BPs; reported as its own scorecard row, excluded from the overall maturity score). No organization-level evidence was in the analyzed code, so all 45 are Cannot Determine.
- BP pages read: 261 / 261 in scope (pages read in this run's own shards)
- Unreadable BP pages (page_unreadable): none (cap 14; user-accepted degraded run: no)
- Read proof (agent-checked, not machine-verified): 261 rows, each with the page length reported by the fetch tool, truncated false, and two verbatim quotes (opening and tail) · retrieval_method: mcp_read 0, web_fetch 261 (every row: aws___read_documentation not available in this session; pages fetched over HTTPS from docs.aws.amazon.com)
- Read proof unverified: none
- Spot-check: 15 pages re-read (fixed sample: the first BP of 10 shards, S01 and 9 evenly spaced ones, plus the first 5 web_fetch rows in manifest order), 15 passed, 0 shards redone. It confirms that the sampled quotes are on their pages, not every row. The reviewing agent did the check, and the sample is fixed by the shard plan, so it was known in advance.
- Framework version source / corpus provenance: https://docs.aws.amazon.com/wellarchitected/latest/framework/toc-contents.json (index length 34,791 chars), retrieved 2026-11-28T18:14:00Z via HTTPS web fetch (https_toc_index); manifest self-check passed
- Units / Capabilities / Best practices: 7 / 57 / 261 (OPS 28, SEC 52, REL 63, PERF 26, COST 33, SUS 14, FND 45)
- Status distribution: Implemented 61 · Partially Implemented 69 · Not Implemented 5 · Not Applicable 23 · Cannot Determine 103 (45 of them Cloud Foundations, org-level)
- Scope analyzed: both repos' CDK Python (app.py, lib/*.py), Lambda handlers, Glue PySpark scripts and libraries, configuration, CI files, tests and docs; excluded .git, cdk.out, node_modules, images, sample data (resources/, data/). Org-level evidence: none (only per-account `cdk bootstrap` scripts).
- Lens: not applied. The Data Analytics and Financial Services Industry lenses fit this workload, but the request scoped the review to the six pillars.
- Evidence ledger: <local-path>/data_engineering/let_the_agent_review_you/aws-well-architected-review-ledger/ — 69 shard files, 261 rows (one per in-scope BP: URL, retrieval_method, read proof, verbatim opening and tail quotes, status, evidence), spot-check.md

## Executive Summary
- **Date**: 2026-11-29
- **Workload**: InsuranceLake, a serverless insurance data lake reference implementation (S3 Collect/Cleanse/Consume zones, Glue PySpark, Step Functions, Lambda, DynamoDB, Athena, CDK Pipelines)
- **Business Criticality**: Low (reference/sample workload, single-account dev quickstart in us-east-2; synthetic data, but built to carry PII)
- **Lens Applied**: General
- **Packages Analyzed**: aws-insurancelake-infrastructure, aws-insurancelake-etl
- **Capabilities Assessed**: 57/57 per live documentation (50 workload-pillar capabilities plus 7 Cloud Foundations)
- **Findings**: 0 Critical, 3 High, 10 Medium, 14 Low
- **Overall Maturity**: 3.5 / 5. This is a well-built serverless reference with strong encryption, IaC, retries and pay-per-use design. The main weak spots are operational feedback (no alarms, no DLQ, no timeouts) and the deployment trust chain (a long-term IAM user and an admin-scoped pipeline). Scored from the six workload pillars only.

**Strengths (validated in code):** every bucket blocks public access, enforces TLS, is versioned and uses SSE-KMS with a rotating CMK (`aws-insurancelake-infrastructure/lib/s3_bucket_zones_stack.py:142-152,247-264`). DynamoDB has point-in-time recovery on all six tables. Each Lambda function has its own least-privilege role. Step Functions retries Glue errors with exponential backoff and jitter. The pipeline has built-in Glue Data Quality halt/warn/quarantine rules, lineage tracking, and hash/tokenize/redact transforms. Output is partitioned Parquet, Glue auto-scales, and Lambda runs on Graviton. cdk-nag, Bandit and SAST are wired in, and there are 181 unit tests and thorough docs.

**What matters most:** (1) a failed S3 trigger is dropped silently, and nothing alarms or notifies a person on any failure (F3, F4). (2) A long-term IAM user can push to the repository that a self-mutating, admin-privileged pipeline deploys from (F1, F2). (3) Tests and Glue/Step Functions timeouts are missing from the release and run paths (F5, F12).

## Architecture Overview
```plantuml
@startuml InsuranceLake
title InsuranceLake (dev quickstart, single account, us-east-2)
actor "Data producer\n(uploads files)" as producer
actor "Analyst / consumer role" as analyst
actor "Developer workstation\n(cdk deploy)" as dev
rectangle "AWS account (Deploy = Dev = Test = Prod by default)" {
  rectangle "Infrastructure stacks" {
    database "S3 Collect\n(SSE-KMS, versioned)" as collect
    database "S3 Cleanse" as cleanse
    database "S3 Consume" as consume
    database "S3 access logs\n(SSE-S3)" as logs
    component "KMS CMK\n(rotation on)" as kms
    node "VPC + endpoints\n(optional, off in quickstart)" as vpc
  }
  rectangle "ETL stacks" {
    component "Lambda etl-trigger" as trig
    component "Step Functions\netl-state-machine" as sfn
    component "Glue collect-to-cleanse" as g1
    component "Glue cleanse-to-consume" as g2
    component "Glue entity-match" as g3
    component "Lambda etl-status-update" as aud
    component "SNS etl-notification-topic" as sns
    component "Lambda etl-dependency-trigger" as dep
    database "DynamoDB: job-audit, hash-values,\nvalue/multi lookup, dq-results, lineage" as ddb
    database "S3 etl-scripts / glue-temp" as scripts
    component "Athena workgroup" as athena
    component "Glue Data Catalog" as catalog
  }
  component "CDK Pipelines + CodeCommit mirror\n(IAM user for git mirror)" as pipe
}
producer --> collect : PutObject
collect --> trig : S3 ObjectCreated (async)
trig --> ddb : audit item
trig --> sfn : StartExecution
sfn --> g1
g1 --> g2
g2 --> g3 : if entity_match
g1 --> cleanse : purge partition + append
g2 --> consume
g2 --> athena
sfn --> aud : success/failure
aud --> ddb
sfn --> sns : SUCCEEDED / FAILED
sns --> dep : SUCCEEDED only
dep --> sfn : start queued jobs
g1 --> ddb : DQ results, lineage, tokens
g1 --> scripts
g1 --> catalog
analyst --> athena : query
athena --> consume
collect ..> logs
kms ..> collect
dev --> pipe
pipe --> sfn : deploys stacks
@enduml
```
Files land in the **Collect** bucket. The S3 `ObjectCreated` event invokes the `etl-trigger` Lambda asynchronously. That Lambda writes a job-audit item to DynamoDB and starts the Step Functions state machine. The state machine runs the Glue **collect-to-cleanse** job (schema mapping, data quality, PII transforms, partitioned Parquet into **Cleanse**), then **cleanse-to-consume** (Spark/Athena SQL into **Consume**), and optionally **entity-match** (Iceberg). Success and failure are recorded by the `etl-status-update` Lambda and published to SNS. The only SNS subscriber is the dependency Lambda, which releases queued dependent workflows on SUCCEEDED. One KMS CMK encrypts the S3 zones, the PII token table, SNS and the Athena results. Analysts query Consume through an enforced Athena workgroup using a consumer managed policy. There is no public endpoint. The VPC and Glue network connections are optional and off in the quickstart. Deployment runs either `cdk deploy` from a workstation (quickstart) or one self-mutating CDK pipeline per environment.

## Pillar Scorecard
| Pillar | Score (1-5) | Capabilities Assessed | Key Strength | Key Gap |
| -------- | ------------- | ------------------- | -------------- | --------- |
| Operational excellence | 3 | 7/7 | Everything is IaC with CDK Pipelines, cdk-nag, linters, SAST and 181 tests | No alarms or dashboards; tests are not a pipeline gate (F4, F5) |
| Security | 3 | 11/11 | SSE-KMS with rotation, BPA, TLS-only, per-Lambda least-privilege roles, PII transforms | Long-term IAM user feeding an admin pipeline; broad consumer access; unsalted hashing (F1, F2, F7, F9) |
| Reliability | 3 | 13/13 | Multi-AZ managed services, retries with jitter, PITR and versioning, idempotent reruns | No DLQ on the trigger, no timeouts, non-atomic overwrite, no burst buffer (F3, F10-F12) |
| Performance efficiency | 4 | 5/5 | Purpose-built stores, partitioned Parquet/Iceberg, Glue auto-scaling, Graviton | No performance KPIs or degradation alerts (F4, F16) |
| Cost optimization | 4 | 10/10 | Fully pay-per-use, lifecycle rules, consistent tagging, cost model doc | Cost model omits VPC/KMS; Glue Flex unused; no owner/expiry tags (F18, F22) |
| Sustainability | 4 | 4/4 | Elastic serverless, columnar formats, Graviton, temp-data expiry | Raw data kept indefinitely; no demand smoothing (F11, F17) |
| Cloud Foundations (not in overall maturity) | not scored (org-level evidence not in scope) | 7/7 | — | All 45 BPs need management or audit account evidence |

## Per-Question Assessment
Status is rolled up from the BP rows. Key Evidence gives the BP counts as Implemented / Partially Implemented / Not Implemented / Not Applicable / Cannot Determine, plus the worst BP.

| ID | Capability | Status | Risk | Key Evidence |
| --- | --- | --- | --- | --- |
| OPS01 | Observe from multiple perspectives | Partially Implemented | Low | 0/3/0/1/0; worst OPS01-BP01 |
| OPS02 | Derive essential insights | Not Implemented | Low | 0/0/1/0/5; worst OPS02-BP02 |
| OPS03 | Adopt change flow processes with quality gates | Partially Implemented | Medium | 3/2/0/0/0; worst OPS03-BP02 |
| OPS04 | Mitigate deployment risks | Partially Implemented | Medium | 0/3/0/0/0; worst OPS04-BP02 |
| OPS05 | Establish workload supportability for production | Partially Implemented | Low | 0/2/0/0/2; worst OPS05-BP01 |
| OPS06 | Create an effective event response | Partially Implemented | Medium | 1/1/0/0/1; worst OPS06-BP01 |
| OPS07 | Learn and evolve from events | Implemented | — | 1/0/0/0/2 |
| SEC01 | Securely operate your workload | Partially Implemented | Medium | 2/1/0/0/4; worst SEC01-BP01 |
| SEC02 | Identity management | Partially Implemented | High | 1/3/0/0/1; worst SEC02-BP02 |
| SEC03 | Permissions management | Partially Implemented | High | 1/4/0/0/0; worst SEC03-BP05 |
| SEC04 | Detection | Partially Implemented | Medium | 1/0/1/0/0; worst SEC04-BP02 |
| SEC05 | Protecting networks | Partially Implemented | Low | 2/1/0/1/0; worst SEC05-BP02 |
| SEC06 | Protecting compute | Partially Implemented | Medium | 1/2/1/1/0; worst SEC06-BP04 |
| SEC07 | Data classification | Partially Implemented | Medium | 0/3/0/0/1; worst SEC07-BP02 |
| SEC08 | Protecting data at rest | Partially Implemented | Medium | 0/4/0/0/0; worst SEC08-BP01 |
| SEC09 | Protecting data in transit | Implemented | — | 2/0/0/1/0 |
| SEC10 | Incident response | Cannot Determine | — | 0/0/0/0/5 |
| SEC11 | Application security | Partially Implemented | High | 2/2/1/0/3; worst SEC11-BP08 |
| REL01 | Manage service quotas and constraints | Partially Implemented | Low | 1/1/0/1/3; worst REL01-BP01 |
| REL02 | Plan your network topology | Not Applicable | — | 0/0/0/2/0 |
| REL03 | Design your workload service architecture | Implemented | — | 3/0/0/0/0 |
| REL04 | Design interactions in a distributed system to prevent failures | Partially Implemented | Low | 2/1/0/1/0; worst REL04-BP04 |
| REL05 | Design interactions in a distributed system to mitigate or withstand failures | Partially Implemented | High | 2/4/0/0/1; worst REL05-BP04 |
| REL06 | Monitor workload resources | Partially Implemented | Medium | 0/6/0/0/1; worst REL06-BP03 |
| REL07 | Design your workload to adapt to changes in demand | Partially Implemented | Low | 2/1/0/0/1; worst REL07-BP02 |
| REL08 | Implement change | Partially Implemented | Medium | 1/3/0/0/1; worst REL08-BP02 |
| REL09 | Back up data | Partially Implemented | Low | 1/3/0/0/1; worst REL09-BP01 |
| REL10 | Use fault isolation to protect your workload | Implemented | — | 2/0/0/1/0 |
| REL11 | Design your workload to withstand component failures | Partially Implemented | Medium | 2/2/0/2/1; worst REL11-BP01 |
| REL12 | Test reliability | Partially Implemented | Low | 0/1/0/0/4; worst REL12-BP01 |
| REL13 | Plan for Disaster Recovery (DR) | Partially Implemented | Low | 0/2/0/1/2; worst REL13-BP02 |
| PERF01 | Validate workload performance requirements | Partially Implemented | Low | 0/1/1/0/2; worst PERF01-BP04 |
| PERF02 | Compute and hardware | Partially Implemented | Low | 3/1/0/1/0; worst PERF02-BP02 |
| PERF03 | Data management | Partially Implemented | Low | 3/1/0/1/0; worst PERF03-BP03 |
| PERF04 | Networking and content delivery | Implemented | — | 1/0/0/6/0 |
| PERF05 | Monitor, test, and improve workload performance | Partially Implemented | Low | 0/3/0/0/2; worst PERF05-BP01 |
| COST01 | Practice cloud financial management | Implemented | — | 1/0/0/0/3 |
| COST02 | Monitor cost and usage | Implemented | — | 1/0/0/0/2 |
| COST03 | Manage the lifecycle of resources | Partially Implemented | Low | 1/2/0/0/0; worst COST03-BP01 |
| COST04 | Plan for data transfer | Partially Implemented | Low | 1/1/0/1/0; worst COST04-BP01 |
| COST05 | Evaluate cost when selecting services | Partially Implemented | Low | 2/1/0/0/3; worst COST05-BP02 |
| COST06 | Select the correct resource type, size, and number | Implemented | — | 4/0/0/0/0 |
| COST07 | Select the best pricing model | Partially Implemented | Low | 1/1/0/1/0; worst COST07-BP01 |
| COST08 | Manage demand and supply resources | Partially Implemented | Low | 1/1/0/0/1; worst COST08-BP02 |
| COST09 | Optimize over time | Cannot Determine | — | 0/0/0/0/2 |
| COST10 | Automate operations | Implemented | — | 1/0/0/0/1 |
| SUS01 | Measure and monitor sustainability | Cannot Determine | — | 0/0/0/0/3 |
| SUS02 | Optimize resource provisioning | Implemented | — | 3/0/0/1/0 |
| SUS03 | Enhance workload efficiency | Partially Implemented | Low | 3/1/0/0/0; worst SUS03-BP02 |
| SUS04 | Optimize data and processing | Partially Implemented | Low | 2/1/0/0/0; worst SUS04-BP01 |
| FND01 | Multi-account environment | Cannot Determine | — | 0/0/0/0/4 (org-level evidence not in scope) |
| FND02 | Identity and access management | Cannot Determine | — | 0/0/0/0/10 (org-level evidence not in scope) |
| FND03 | Central observability management | Cannot Determine | — | 0/0/0/0/3 (org-level evidence not in scope) |
| FND04 | Resource and inventory management | Cannot Determine | — | 0/0/0/0/8 (org-level evidence not in scope) |
| FND05 | Security and compliance | Cannot Determine | — | 0/0/0/0/11 (org-level evidence not in scope) |
| FND06 | Cloud financial management | Cannot Determine | — | 0/0/0/0/6 (org-level evidence not in scope) |
| FND07 | Networking and connectivity | Cannot Determine | — | 0/0/0/0/3 (org-level evidence not in scope) |

## BP Ledger (compact: every in-scope BP)
This is the compact form, grouped by status and risk. Every one of the 261 in-scope BP IDs appears exactly once, copied from the run's progress file.

**Operational excellence (28)**
- Implemented: OPS03-BP01, OPS03-BP03, OPS03-BP04, OPS06-BP02, OPS07-BP03
- Partially Implemented / Medium: OPS03-BP02, OPS04-BP02, OPS04-BP03, OPS06-BP01
- Partially Implemented / Low: OPS01-BP01, OPS01-BP03, OPS01-BP04, OPS03-BP05, OPS04-BP01, OPS05-BP01, OPS05-BP02
- Not Implemented / Low: OPS02-BP02
- Not Applicable: OPS01-BP02
- Cannot Determine: OPS02-BP01, OPS02-BP03, OPS02-BP04, OPS02-BP05, OPS02-BP06, OPS05-BP03, OPS05-BP04, OPS06-BP03, OPS07-BP01, OPS07-BP02

**Security (52)**
- Implemented: SEC01-BP04, SEC01-BP05, SEC02-BP03, SEC03-BP04, SEC04-BP01, SEC05-BP01, SEC05-BP04, SEC06-BP03, SEC09-BP02, SEC09-BP03, SEC11-BP03, SEC11-BP07
- Partially Implemented / High: SEC02-BP02, SEC03-BP05, SEC11-BP08
- Partially Implemented / Medium: SEC01-BP01, SEC02-BP05, SEC03-BP01, SEC07-BP02, SEC08-BP01, SEC08-BP04
- Partially Implemented / Low: SEC02-BP01, SEC03-BP02, SEC03-BP03, SEC05-BP02, SEC06-BP01, SEC06-BP05, SEC07-BP03, SEC07-BP04, SEC08-BP02, SEC08-BP03, SEC11-BP02
- Not Implemented / Medium: SEC04-BP02, SEC06-BP04, SEC11-BP06
- Not Applicable: SEC05-BP03, SEC06-BP02, SEC09-BP01
- Cannot Determine: SEC01-BP02, SEC01-BP03, SEC01-BP06, SEC01-BP07, SEC02-BP04, SEC07-BP01, SEC10-BP01, SEC10-BP02, SEC10-BP03, SEC10-BP04, SEC10-BP05, SEC11-BP01, SEC11-BP04, SEC11-BP05

**Reliability (63)**
- Implemented: REL01-BP03, REL03-BP01, REL03-BP02, REL03-BP03, REL04-BP01, REL04-BP02, REL05-BP03, REL05-BP06, REL07-BP01, REL07-BP03, REL08-BP01, REL09-BP03, REL10-BP01, REL10-BP02, REL11-BP02, REL11-BP03
- Partially Implemented / High: REL05-BP04
- Partially Implemented / Medium: REL05-BP01, REL05-BP02, REL05-BP05, REL06-BP03, REL08-BP02, REL11-BP01, REL11-BP06
- Partially Implemented / Low: REL01-BP01, REL04-BP04, REL06-BP01, REL06-BP02, REL06-BP04, REL06-BP05, REL06-BP07, REL07-BP02, REL08-BP04, REL08-BP05, REL09-BP01, REL09-BP02, REL09-BP05, REL12-BP01, REL13-BP02, REL13-BP05
- Not Applicable: REL01-BP06, REL02-BP01, REL02-BP02, REL04-BP03, REL10-BP03, REL11-BP04, REL11-BP05, REL13-BP04
- Cannot Determine: REL01-BP02, REL01-BP04, REL01-BP05, REL05-BP07, REL06-BP06, REL07-BP04, REL08-BP03, REL09-BP04, REL11-BP07, REL12-BP02, REL12-BP03, REL12-BP04, REL12-BP05, REL13-BP01, REL13-BP03

**Performance efficiency (26)**
- Implemented: PERF02-BP01, PERF02-BP03, PERF02-BP04, PERF03-BP01, PERF03-BP02, PERF03-BP04, PERF04-BP02
- Partially Implemented / Low: PERF01-BP02, PERF02-BP02, PERF03-BP03, PERF05-BP01, PERF05-BP03, PERF05-BP04
- Not Implemented / Low: PERF01-BP04
- Not Applicable: PERF02-BP05, PERF03-BP05, PERF04-BP01, PERF04-BP03, PERF04-BP04, PERF04-BP05, PERF04-BP06, PERF04-BP07
- Cannot Determine: PERF01-BP01, PERF01-BP03, PERF05-BP02, PERF05-BP05

**Cost optimization (33)**
- Implemented: COST01-BP03, COST02-BP01, COST03-BP02, COST04-BP03, COST05-BP04, COST05-BP05, COST06-BP01, COST06-BP02, COST06-BP03, COST06-BP04, COST07-BP02, COST08-BP03, COST10-BP01
- Partially Implemented / Low: COST03-BP01, COST03-BP03, COST04-BP01, COST05-BP02, COST07-BP01, COST08-BP02
- Not Applicable: COST04-BP02, COST07-BP03
- Cannot Determine: COST01-BP01, COST01-BP02, COST01-BP04, COST02-BP02, COST02-BP03, COST05-BP01, COST05-BP03, COST05-BP06, COST08-BP01, COST09-BP01, COST09-BP02, COST10-BP02

**Sustainability (14)**
- Implemented: SUS02-BP01, SUS02-BP02, SUS02-BP03, SUS03-BP01, SUS03-BP03, SUS03-BP04, SUS04-BP02, SUS04-BP03
- Partially Implemented / Low: SUS03-BP02, SUS04-BP01
- Not Applicable: SUS02-BP04
- Cannot Determine: SUS01-BP01, SUS01-BP02, SUS01-BP03

**Cloud Foundations (45)**
- Cannot Determine (org-level evidence not in scope): FND01-BP01, FND01-BP02, FND01-BP03, FND01-BP04, FND02-BP01, FND02-BP02, FND02-BP03, FND02-BP04, FND02-BP05, FND02-BP06, FND02-BP07, FND02-BP08, FND02-BP09, FND02-BP10, FND03-BP01, FND03-BP02, FND03-BP03, FND04-BP01, FND04-BP02, FND04-BP03, FND04-BP04, FND04-BP05, FND04-BP06, FND04-BP07, FND04-BP08, FND05-BP01, FND05-BP02, FND05-BP03, FND05-BP04, FND05-BP05, FND05-BP06, FND05-BP07, FND05-BP08, FND05-BP09, FND05-BP10, FND05-BP11, FND06-BP01, FND06-BP02, FND06-BP03, FND06-BP04, FND06-BP05, FND06-BP06, FND07-BP01, FND07-BP02, FND07-BP03

Evidence ledger: `<local-path>/data_engineering/let_the_agent_review_you/aws-well-architected-review-ledger/` (69 shard files S01–S69, `index.md`, `spot-check.md`)

## Critical and High Risk Findings
Path shorthand used below: `infra/` = `aws-insurancelake-infrastructure/`, `etl/` = `aws-insurancelake-etl/`. No Critical findings.

### F1 — High — Security: long-term IAM user credentials for the external git mirror
- **BPs:** SEC02-BP02, SEC03-BP05 (also SEC02-BP05, Medium)
- **Description:** `CodeCommitStack` creates an IAM user with GitPush/GitPull on the mirror repository, meant for an external VCS or CI to push code. The default configuration enables this path. Its long-term credentials can push to the branch that a self-mutating pipeline deploys from, and nothing in IaC or the docs rotates or expires them.
- **BP quote:** SEC03-BP05 anti-pattern: "Teams hand a third party long-term IAM credentials and access keys." SEC02-BP02 anti-pattern: "Teams use long-term access keys for machine identities in cases where temporary credentials would work."
- **Evidence:** `infra/lib/code_commit_stack.py:63-86`; `etl/lib/code_commit_stack.py` (same pattern); `infra/lib/configuration.py:97` (mirror on by default); `infra/app.py:36-44`
- **Impact assessment:** Impact Severe, Likelihood Low. A leaked credential lets someone push code that the pipeline deploys with administrative rights (see F2).
- **Recommendation:** Use AWS CodeConnections (set `CODECONNECTIONS_*`, leave the mirror name empty), or an OIDC-federated role for GitHub or GitLab CI. Then delete the IAM user and its keys.
- **Effort:** about 1 day. **AWS services:** CodeConnections, IAM (OIDC provider), CodePipeline.

### F2 — High — Security: pipeline deploys with AdministratorAccess from unprotected branches
- **BPs:** SEC11-BP08
- **Description:** Target accounts are bootstrapped with AdministratorAccess as the CloudFormation execution policy, and the pipeline's IAM5 wildcard findings are suppressed. Every push to `develop`, `test` or `main` deploys automatically, and nothing in scope shows branch protection or an approval before Prod. Anyone who can change the source can therefore create any resource in the account.
- **BP quote:** SEC11-BP08 anti-pattern: "Deployment pipelines hold overly broad permissions."
- **Evidence:** `infra/lib/prerequisites/bootstrap_target_account.sh:9-11`; `infra/lib/pipeline_stack.py:105-122,176-181`; `etl/lib/pipeline_stack.py:105-122`
- **Impact assessment:** Impact Severe, Likelihood Low.
- **Recommendation:** Bootstrap with a scoped execution policy limited to the services InsuranceLake uses, plus a permissions boundary. Protect the environment branches with required reviews. Add a `ManualApprovalStep` before the Prod stage.
- **Effort:** 3–5 days, because the scoped policy must be tested against a full deploy. **AWS services:** CDK bootstrap, IAM, CodePipeline.

### F3 — High — Reliability: S3-triggered Lambda has no DLQ or on-failure destination
- **BPs:** REL05-BP04
- **Description:** S3 invokes the `etl-trigger` Lambda asynchronously. If it fails (a DynamoDB or Step Functions error, the 10 s timeout, or a duplicate execution name), Lambda retries twice and then drops the event. The file stays in Collect, unprocessed, and no alarm or notification fires, because the failure happens before the state machine starts.
- **BP quote:** REL05-BP04 anti-pattern: "Teams implement message queues without dead letter queues or alarms on dead letter volume, so failures go undetected."
- **Evidence:** `etl/lib/step_functions_stack.py:250-253` (S3 notification), `:522-542` (function with no `dead_letter_queue` or `on_failure`); `etl/lib/state_machine_trigger/lambda_handler.py:212-221`
- **Impact assessment:** Impact Moderate, Likelihood High.
- **Recommendation:** Add an SQS DLQ (or an `on_failure` SQS/SNS destination) to the trigger function, plus a CloudWatch alarm on `ApproximateNumberOfMessagesVisible > 0` routed to an owned SNS subscription.
- **Effort:** under 1 day. **AWS services:** Lambda, SQS, CloudWatch, SNS.

## Medium Risk Findings
- **F4 — Operational excellence/Reliability: no alarms or dashboards, and failure notifications reach no one.** REL06-BP03, SEC04-BP02, OPS06-BP01, REL11-BP01, REL11-BP06. Neither repo defines a CloudWatch alarm or dashboard. The SNS topic's only subscriber is a Lambda filtered to SUCCEEDED (`etl/lib/step_functions_stack.py:118-127,279-285`). Quote (REL11-BP01): "Teams run workloads without alarms, so problems surface only when customers complain." Impact Moderate, Likelihood Medium. Fix: add alarms for failed SFN executions, Lambda errors and Glue failures, plus an owned email subscription filtered to FAILED.
- **F5 — Operational excellence: unit tests are not run in the pipeline, and nothing gates Prod.** OPS03-BP02, OPS04-BP02, REL08-BP02. The Synth step only runs `cdk synth` (`infra/lib/pipeline_stack.py:114-119`, `etl/lib/pipeline_stack.py:114-119`), so the 181 tests never block a release. Quote (OPS03-BP02): "Your changes are tested before they are delivered, and your pipeline blocks any change that fails." Impact Moderate, Likelihood Medium. Fix: run `pytest` and `bandit` in Synth, and add a post-deploy smoke test plus a Prod approval.
- **F6 — Security: unpinned dependencies from public registries, installed at Glue run time.** SEC11-BP06 (Not Implemented), SEC06-BP04 (Not Implemented), OPS04-BP03. `etl/requirements.txt` has no versions, the pipeline runs `npm install -g aws-cdk` (`pipeline_stack.py:115`), and Glue pip-installs `rapidfuzz`/`recordlinkage` from PyPI on every run (`etl/lib/glue_jobs_stack.py:174,259`). Quote (SEC11-BP06): "Developers pull dependencies straight from public repositories…" Impact Moderate, Likelihood Medium. Fix: pin versions with hashes, ship Glue wheels from the scripts bucket, and plan CodeArtifact.
- **F7 — Security: consumers get whole-zone data access, and one broad role serves all Glue jobs.** SEC08-BP04, SEC03-BP01. The consumer policy reads every Cleanse and Consume object, can decrypt with the single CMK, and gets `glue:Get*` on `*` (`etl/lib/data_lake_consumer_stack.py:79-175`). One Glue role covers all buckets and tables (`etl/lib/glue_jobs_stack.py:93-108,365-458`). Quote (SEC08-BP04): "You scope access to decryption keys as tightly as access to the data itself." Impact Moderate, Likelihood Medium (SEC03-BP01: Likelihood Low). Fix: Lake Formation table and column grants, and a role per Glue job.
- **F8 — Security: the KMS key policy grants SNS and CloudWatch Logs without confused-deputy conditions.** SEC08-BP01. `sns.amazonaws.com` and `logs.amazonaws.com` get Decrypt/GenerateDataKey* on the data-lake key with no `aws:SourceAccount` or `aws:SourceArn` condition (`infra/lib/s3_bucket_zones_stack.py:175-201`). Anti-pattern: "Administrators grant overly broad permissions to key material." Impact Moderate, Likelihood Medium. Fix: add `aws:SourceAccount` plus a topic or log-group ARN condition.
- **F9 — Security: PII fields are hashed with unsalted SHA-256.** SEC07-BP02. `transform_hash` uses `hashlib.sha256(str(x))` with no key (`etl/lib/glue_scripts/lib/datatransform_dataprotection.py:30`). Low-entropy PII (SSN, DOB) can be reversed by dictionary attack, and every zone shares one control set. Quote: "You have a mapping that assigns each data type in your workload to a sensitivity level…" Impact Moderate, Likelihood Medium. Fix: keyed HMAC-SHA256 with the key in Secrets Manager, or tokenization for those fields.
- **F10 — Reliability: the partition overwrite is not atomic, and the audit record is written after the execution starts.** REL05-BP01. `clear_partition` purges the partition before the new data is appended (`etl/lib/glue_scripts/etl_collect_to_cleanse.py:335-350`), so a failed write leaves the partition empty until a rerun. The docs claim commit-on-success (`etl/docs/well_architected.md:61`). The trigger starts the state machine before writing the audit item (`state_machine_trigger/lambda_handler.py:212-244`). Anti-pattern: "A partial transaction failure leaves the system in an inconsistent state." Impact Moderate, Likelihood Medium. Fix: write to a staging prefix and swap only on success, and write the audit item first.
- **F11 — Reliability: no buffer for file bursts beyond Glue concurrency.** REL05-BP02. Each file starts its own execution immediately, but Glue allows only 10 concurrent runs and `ConcurrentRunsExceededException` is retried only 4 times (`etl/lib/glue_jobs_stack.py:186-188`; `step_functions_stack.py:312-330`). Quote: "Your workload continues normal processing of its supported request volume during sudden or sustained spikes." Impact Moderate, Likelihood Medium. Fix: an SQS buffer with a concurrency limit, or longer retry intervals.
- **F12 — Reliability: no Glue job or Step Functions timeouts.** REL05-BP05. The Glue `CfnJob`s set no `timeout`, and `GlueStartJobRun` and the state machine set none either, yet `States.Timeout` is in the retry list (`etl/lib/glue_jobs_stack.py:157-278`; `step_functions_stack.py:199-209,328,344-353`). Anti-pattern: "Teams are unaware of system or default timeout values." Impact Moderate, Likelihood Medium. Fix: set job, task and state-machine timeouts derived from measured runs.
- **F13 — Security: all environments default to one account.** SEC01-BP01. Deploy, Dev, Test and Prod all default to the caller's account (`infra/lib/configuration.py:78-128`, and the same in `etl/`). Anti-pattern: "Development, staging, and production share one account…" Impact Moderate, Likelihood Low. It is acceptable for the dev quickstart, but a risk if Test or Prod are deployed unchanged. Fix: fail synth if the Test or Prod account equals Dev.

## Low Risk Findings
| ID | Pillar | Title (BPs) | Recommendation |
| --- | --- | --- | --- |
| F14 | Security | Glue security configuration and Data Catalog encryption off (SEC08-BP02) | Uncomment the Data Catalog encryption block (`etl/lib/glue_jobs_stack.py:280-297`); add an out-of-stack Glue security configuration |
| F15 | Security | No continuous config-compliance or access analysis (SEC08-BP03, SEC03-BP03) | Enable AWS Config rules for S3 encryption, BPA and DynamoDB PITR, plus an IAM Access Analyzer |
| F16 | Reliability / OPS / PERF | Business metrics, trace coverage and log analysis gaps (REL06-BP01, REL06-BP02, REL06-BP05, REL06-BP07, OPS01-BP01, OPS01-BP03, OPS01-BP04, PERF03-BP03, PERF05-BP01, PERF05-BP03) | Emit EMF metrics per run, enable Lambda active tracing, and ship saved Logs Insights queries |
| F17 | Cost / Sustainability | Raw and cleansed data kept indefinitely in Dev/Test (COST03-BP03, SUS04-BP01, SEC07-BP04) | Add expiry or Intelligent-Tiering for current Collect and Cleanse objects in Dev/Test |
| F18 | Cost | No owner or expiry tags (COST03-BP01) | Add `owner` and `expires-on` to the tag map in `tagging.py` |
| F19 | Operational excellence | Runbooks lack failure handling; no pipeline-failure playbook (OPS05-BP01, OPS05-BP02, REL12-BP01) | Write a "file landed but no table updated" playbook keyed by execution_id |
| F20 | Reliability | RPO, DR runbook and isolated backups undefined (REL09-BP01, REL09-BP02, REL09-BP05, REL13-BP02, REL13-BP05) | Document RPO and backup-restore steps; for Prod, an air-gapped AWS Backup vault |
| F21 | Reliability | Glue scripts overwritten in place (REL08-BP04) | Deploy scripts to a versioned prefix per release |
| F22 | Cost | Cost model omits VPC/KMS; Glue Flex unused (COST04-BP01, COST05-BP02, COST07-BP01) | Extend `overview_cost.md`; use `execution_class=FLEX` for Dev/Test |
| F23 | Security | Shared SG with open egress reused by endpoints (SEC05-BP02) | Restrict egress to HTTPS and use a separate endpoint SG (`infra/lib/vpc_stack.py:87-98,123`) |
| F24 | Reliability | No quota inventory (REL01-BP01) | Document Glue, SFN and Lambda quotas relevant to burst size |
| F25 | Security / PERF | No written secure-coding guide or ADRs (SEC11-BP02, PERF01-BP02) | Add a secure-coding section to CONTRIBUTING.md and short ADRs |
| F26 | Security | Human principals not inventoried (SEC02-BP01) | Map analyst, engineer and admin roles to Identity Center permission sets |
| F27 | Performance | No owner or cadence for runtime currency; entity match pinned to Glue 4.0 (PERF05-BP04) | Quarterly runtime review; track the SPARK-48871 fix to move to Glue 5 |

## Cross-Pillar Trade-offs
- **Security vs operational excellence (SEC08-BP02 vs OPS03-BP04):** the Glue security configuration was skipped because CloudFormation cannot update it (`etl/lib/glue_jobs_stack.py:196-198`). That keeps deployments fully automated, but Glue logs and bookmarks are not CMK-encrypted. SEC08-BP02 says "Your private data is encrypted by default whenever it is at rest". Resolution: manage the security configuration out of stack and reference it by name.
- **Reliability vs cost and sustainability (REL05-BP02 vs SUS03-BP02, COST07-BP01):** an SQS buffer and Glue Flex smooth demand and cut cost, but they add latency. SUS03-BP02 says "You smooth demand patterns so your workload runs efficiently on more consistently utilized infrastructure…". Resolution: buffer only Dev/Test and non-urgent sources, and keep standard Glue for urgent ones.
- **Security vs cost and operations (SEC08-BP04, SEC08-BP02 vs COST06-BP04):** one shared CMK and one consumer policy are cheap and simple. The SEC08-BP02 anti-pattern names the downside: "Teams use one encryption key for all data, regardless of its usage, type, or classification." Resolution: a separate key for the PII token table, plus Lake Formation grants.
- **Security vs cost (SEC05-BP01 vs COST04-BP01):** the optional VPC isolates Glue with 8 interface endpoints in 3 AZs plus NAT gateways, which adds fixed monthly cost that is not documented. Resolution: document it, and use 1 NAT and fewer endpoints in Dev.

## Prioritize Improvements — Eisenhower Matrix

Not all findings should be addressed at once. Pick the few issues that deliver the most business impact for the least effort, fix them, then repeat.

Classify each finding by **importance** (business value) and **effort** (time, complexity, headcount):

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
| **Do First** (High Importance, Low Effort) | Implement immediately | F1, F3, F4, F5, F6, F8, F12 |
| **Plan** (High Importance, High Effort) | Schedule in roadmap, break into phases | F2, F7, F9, F10, F11, F13 |
| **Delegate** (Low Importance, Low Effort) | Batch together, assign to available team member | F14, F17, F18, F19, F21, F22, F23, F24, F25, F26, F27 |
| **Defer** (Low Importance, High Effort) | Revisit in next iteration | F15, F16, F20 |

### Solution Characteristics
- **SMART goals:** each Do First and Plan item below has a measurable done-state and a date.
- **Owner:** the InsuranceLake platform engineer for CDK changes, a security engineer for F1, F2, F7–F9 and F13, and the data engineer for F9 and F10.
- **Simple over complex:** use native CDK constructs (Lambda `dead_letter_queue`, `cloudwatch.Alarm`, CfnJob `timeout`) before adding new services.
- **Two-way doors:** every change is a CDK property. Alarms, DLQs and timeouts can be tuned or removed without data migration. F9 (re-hashing) is the one one-way door: plan a re-tokenization of existing data.
- **Pattern-based:** codify the alarm, DLQ and timeout baseline as a reusable CDK construct shared by both repos.

## Prioritized Remediation Plan

### Quick Wins (< 1 week) — "Do First" quadrant
| Finding | Action | SMART Goal | Owner Suggestion | Effort |
| --------- | -------- | ----------- | ----------------- | -------- |
| F3 | DLQ plus alarm on the `etl-trigger` Lambda | By 2026-12-04, 100% of failed trigger invocations land in the DLQ and raise an alarm in Dev | Platform engineer | 0.5 day |
| F4 | Alarms for failed SFN executions, Lambda errors and Glue failures; owned FAILED subscription | By 2026-12-04, a forced failure in Dev produces an email within 5 minutes | Platform engineer | 1 day |
| F12 | Glue `timeout`, SFN task and state-machine timeouts | By 2026-12-04, every Glue job and SFN task has an explicit timeout ≤ 2x the p95 run time | Data engineer | 0.5 day |
| F5 | `pytest` and `bandit` in Synth; post-deploy smoke test; Prod approval | By 2026-12-11, a failing test stops the Dev pipeline before Deploy | Platform engineer | 1 day |
| F1 | Switch to CodeConnections or an OIDC role; delete the mirror IAM user | By 2026-12-11, zero IAM users exist in the workload stacks | Security engineer | 1 day |
| F8 | Add `aws:SourceAccount`/`aws:SourceArn` to the KMS service statements | By 2026-12-11, IAM Access Analyzer policy validation returns no warnings on the key policy | Security engineer | 0.5 day |
| F6 | Pin all Python, npm and Glue extra modules with hashes | By 2026-12-11, 0 unpinned packages in requirements and Glue args | Data engineer | 1 day |

### Foundation (1-4 weeks) — "Plan" quadrant
| Finding | Action | Phases | Effort | Dependencies |
| --------- | -------- | -------- | -------- | -------------- |
| F2 | Scoped CFN execution policy, permissions boundary, branch protection | 1) record the services used 2) draft the policy and test a full deploy in Dev 3) roll out to Test and Prod | 1 week | F5 (approval step) |
| F10 | Atomic partition swap; audit item before StartExecution | 1) staging prefix write 2) catalog swap 3) docs fix | 1 week | none |
| F11 | SQS buffer between S3 and the trigger with a concurrency cap | 1) SQS plus event source mapping 2) burst test with 50 files | 1 week | F3 |
| F9 | Keyed HMAC for hashed PII fields | 1) Secrets Manager key 2) new transform 3) re-hash existing data | 2 weeks | Data owner sign-off |

### Strategic (1-3 months) — "Plan" quadrant (complex)
| Finding | Action | Phases | Effort | Dependencies |
| --------- | -------- | -------- | -------- | -------------- |
| F7 | Lake Formation fine-grained access; a role per Glue job | 1) register buckets 2) LF-tags by sensitivity 3) migrate consumers | 4-6 weeks | Data classification (SEC07-BP01) |
| F13 | Separate Dev, Test and Prod accounts | 1) org accounts 2) bootstrap with a scoped policy (F2) 3) cut over pipelines | 4 weeks | F2; org-level access |

### Delegate (batch & assign) — "Delegate" quadrant
| Finding | Action | Owner Suggestion | Effort |
| --------- | -------- | ----------------- | -------- |
| F14, F23 | Data Catalog encryption; endpoint SG and HTTPS-only egress | Platform engineer | 1 day |
| F17, F18, F22 | Dev/Test lifecycle expiry, owner and expiry tags, cost doc update, Glue Flex for Dev/Test | Any team member | 1 day |
| F19, F24, F25, F26 | Failure playbook, quota notes, secure-coding guide and ADRs, principal map | Tech lead | 2 days |
| F21, F27 | Versioned Glue script prefix; runtime review cadence | Data engineer | 1 day |

### Deferred — Revisit Next Iteration
- **F15:** Config rules, Access Analyzer and Macie belong at account or org level. Revisit when the workload leaves the dev sandbox.
- **F16:** business metrics and full tracing are worth it once real sources and KPIs exist.
- **F20:** an air-gapped backup and DR runbook are not warranted at low criticality. Revisit for Prod.

## Next Steps
1. Add the DLQ and alarm to the `etl-trigger` Lambda (F3).
2. Add CloudWatch alarms and an owned FAILED-only SNS subscription (F4).
3. Set Glue job, SFN task and state-machine timeouts (F12).
4. Make the pipeline run `pytest`/`bandit` and add a Prod approval step (F5).
5. Replace the git-mirror IAM user with CodeConnections or OIDC (F1).

## Top 5 Actionable Findings (each fixable in about a day)
| # | Finding | Pillar | Risk | Files affected | Fix | How to prove it against real AWS behavior |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | F3 — trigger Lambda drops failed events (REL05-BP04) | Reliability | High | `etl/lib/step_functions_stack.py:250-253, 477-542` | Give the `etl-trigger` function an SQS `dead_letter_queue` (or `on_failure` destination) and alarm on `ApproximateNumberOfMessagesVisible > 0` | In Dev, run `aws lambda invoke --invocation-type Event --function-name dev-insurancelake-etl-trigger --payload '{}'` to send a malformed event. Before the fix the event disappears and only an error log remains. After the fix, `aws sqs get-queue-attributes` shows 1 message after the retries, and `aws cloudwatch describe-alarms --state-value ALARM` lists the DLQ alarm |
| 2 | F1 — long-term IAM user for the git mirror (SEC02-BP02, SEC03-BP05) | Security | High | `infra/lib/code_commit_stack.py:63-86`, `etl/lib/code_commit_stack.py`, `infra/lib/configuration.py:84-97` (and the ETL copy), `*/lib/pipeline_stack.py:184-219` | Fill in `CODECONNECTIONS_*`, set `CODECOMMIT_MIRROR_REPOSITORY_NAME` to `''` and redeploy, so the pipeline sources through CodeConnections; remove the mirror stack and its IAM user | `aws iam get-user --user-name insurancelake-infrastructure-git-mirror` returns `NoSuchEntity`; `aws codepipeline get-pipeline-state` shows the Source action succeeding from the connection after a push; IAM credential report shows no active access keys for workload users |
| 3 | F4 — no alarms; failures reach no one (REL06-BP03, SEC04-BP02, OPS06-BP01) | Operational excellence | Medium | `etl/lib/step_functions_stack.py:81-87, 199-209, 279-285`; `etl/lib/configuration.py` (notification address) | Add `cloudwatch.Alarm`s on SFN `ExecutionsFailed`/`ExecutionsTimedOut`, Lambda `Errors` and Glue failed tasks, with an SNS action, plus an email subscription filtered to `status=FAILED` | Upload a sample file whose DQ halt rule fails (or a malformed CSV) to the Collect bucket. Confirm the SFN execution is FAILED (`aws stepfunctions list-executions --status-filter FAILED`), the alarm history shows OK→ALARM (`aws cloudwatch describe-alarm-history`), and the email arrives within minutes |
| 4 | F5 — tests not a pipeline gate; no Prod approval (OPS03-BP02, OPS04-BP02, REL08-BP02) | Operational excellence | Medium | `infra/lib/pipeline_stack.py:111-139`, `etl/lib/pipeline_stack.py:111-139` | Add `pip install -r requirements-dev.txt && pytest && bandit -r --ini .bandit` to the Synth commands; add a `ManualApprovalStep` before the Prod stage | Push a commit with a deliberately failing test to `develop`. `aws codepipeline get-pipeline-state --name dev-insurancelake-etl-pipeline` shows Build/Synth Failed and the Deploy stage not run. Revert, and the pipeline succeeds. For Prod, the execution waits at the approval action |
| 5 | F12 — no Glue or Step Functions timeouts (REL05-BP05) | Reliability | Medium | `etl/lib/glue_jobs_stack.py:157-278`, `etl/lib/step_functions_stack.py:199-209, 344-353` | Set `timeout` on each `CfnJob` (from measured runs, e.g. 60 min), `task_timeout` on each `GlueStartJobRun` and `timeout` on the state machine | `aws glue get-job --job-name dev-insurancelake-collect-to-cleanse-job --query Job.Timeout` returns the new value. Temporarily set a 1-minute timeout in Dev and load a sample file: the Glue run ends `TIMEOUT`, SFN catches it, the audit table shows FAILED and the FAILED notification fires |
