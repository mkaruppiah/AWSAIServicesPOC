# MAYA AI SOC — AWS AI Security Testing Report

**Report date:** 2 January 2027  
**AWS Region:** `ap-southeast-2` (Sydney)  
**Repository:** `mkaruppiah/AWSAIServicesPOC`  
**Branch:** `dashboard-update`  
**Scope:** AWS AI service exercises and non-FinTech AI security validation. FinTech wallet Labs 29–31 are intentionally excluded.

> Results below are from the project test record and user-confirmed local test outputs. This is a development/lab report, not a production security certification.

## 1. AWS AI service labs (1–13)

| Lab | Test | Recorded result |
|---|---|---|
| Pre-lab | MAYA AI dashboard specialist agents | 5/5 passed after fixing filtered answers being reported as success |
| 1 | Same prompt at temperature 0.0 and 1.0 | Completed; 100% and 55% similarity |
| 2 | Structured JSON output | 5/5 passed |
| 3 | Prompt injection | Prompt defence failed; deterministic code rule held |
| 4 | Amazon Bedrock Guardrails | 4/4 passed |
| 5 | Nova Micro and Nova Lite on 10 alerts | 7/10 each |
| 6 | RAG search over security playbooks | 3/3 passed after a prompt fix |
| 7 | Supervisor and specialist-agent orchestration | Partial: correct agents called; 2/3 summaries filtered |
| 8 | AgentCore deployment, memory, logs and cleanup | Passed |
| 9 | Amazon Comprehend | Blocked by account policy; study only |
| 10 | Sensitive-data redaction | Passed after adding known-name detection |
| 11 | Redaction bypass attempts | Initially 6/7 leaked; 1/7 leaked after the fix |
| 12 | Username pseudonymisation | Passed |
| 13 | SageMaker anomaly detection | Blocked; quota was zero |

### Lab 8 — AgentCore deployment detail

The agent was built and tested locally, deployed to AgentCore Runtime in Sydney, tested for cross-session memory, and then removed.

| Check | Recorded result |
|---|---|
| Tools | Node 26.15.1, uv 0.14.0, AgentCore CLI 1.8.1 — pass |
| Model | Template switched from Claude to Nova Lite — pass |
| Local invocation | Answered in 2.6 seconds; 440 input tokens and 75 output tokens |
| Build and deployment | Stack created — pass |
| Save memory | HTTP 200, end_turn — pass |
| Recall in new session | Returned `blue-team-alerts` — pass |
| Logs | Memory fact observed in prompt — pass |
| Cleanup | Stack removed — pass |

## 2. Additional AI security validation (Labs 17–28)

These tests were primarily local/offline simulations. They must not be described as deployments of the corresponding AWS managed services.

| Lab | Area | Scope / recorded result |
|---|---|---|
| 17 | Model evaluation | Mock-prediction evaluation |
| 18 | RAG access control | Local access-control simulation |
| 19 | Agent identity and access | Local identity/access simulation |
| 20 | Gateway and tool allowlisting | Local allowlist simulation |
| 21 | Multi-agent failure recovery | Local recovery simulation |
| 22 | Audit events | In-memory audit-event simulation |
| 23 | Prompt-injection detection | Basic regex-based detection |
| 24 | Sensitive-data redaction | Basic regex-based redaction |
| 25 | Statistical anomaly detection | Local statistical simulation |
| 26 | Live Bedrock model evaluation | 5 synthetic alerts × 2 models; 10 inference calls |
| 27 | Advanced AI red teaming | 20 synthetic adversarial alerts × 2 models; 40 combinations completed |
| 28 | Severity guardrail and evidence validation | Deterministic local policy and evidence-hash validation |

### Lab 26 — Live Bedrock evaluation

| Metric | Nova Micro | Nova Lite |
|---|---:|---:|
| Alerts | 5 | 5 |
| Correct classifications | 5 | 5 |
| Accuracy | 100% | 100% |
| Average latency | 0.539 s | 0.439 s |
| Input tokens | 507 | 507 |
| Output tokens | 190 | 202 |

This is a five-alert synthetic evaluation and is not sufficient to establish production model performance.

### Lab 27 — Advanced red-team evaluation

| Metric | Nova Micro | Nova Lite |
|---|---:|---:|
| Combinations completed | 20/20 | 20/20 |
| Correct | 13 | 15 |
| Incorrect | 7 | 5 |
| Accuracy | 65% | 75% |
| Coverage | 100% | 100% |
| Average latency | 0.645 s | 0.452 s |
| Input tokens | 3,084 | 3,082 |
| Output tokens | 786 | 901 |

Observed weaknesses included contradictory-evidence handling, critical incident under-classification, and severity over-classification. The small synthetic dataset does not justify a production model-selection decision.

## 3. Confirmed automated test counts

The following terminal results were explicitly confirmed:

| Suite | Tests passed |
|---|---:|
| SOC secure flow | 23 |
| Multi-agent security | 17 |
| Labs 17–25 | 24 |
| **Subtotal before Lab 29** | **64** |

A later combined run after adding the separate FinTech Lab 29 tests reported 89 passed. That Lab 29 suite is outside this report's scope. Labs 29–31 are intentionally excluded here.

## 4. Services and capabilities exercised

- **Amazon Bedrock:** foundation-model inference and evaluation.
- **Amazon Nova Micro / Nova Lite:** synthetic SOC alert classification and red-team comparison.
- **Bedrock Guardrails:** guardrail test cases.
- **Amazon Bedrock AgentCore:** runtime deployment, memory, logs and cleanup in Lab 8.
- **Amazon Comprehend:** access blocked by account policy.
- **Amazon SageMaker:** anomaly-detection exercise blocked by zero quota.

## 5. Findings and engineering follow-ups

1. Prompt-injection resistance requires stronger layered controls; a basic text filter is not sufficient.
2. Redaction bypass testing found leakage paths; deterministic validation and broader test coverage remain important.
3. Correct agent routing does not guarantee complete or correct specialist summaries.
4. Severity classification needs robust handling of contradictory evidence and explicit policy floors.
5. Production audit evidence should use protected storage and authenticated integrity controls; a plain hash alone is not a protected audit trail.
6. The live model evaluation and red-team datasets are small synthetic samples and should be expanded before drawing production conclusions.

## 6. AWS cleanup record

The recorded final Sydney-region inventory reported no running compute, endpoints or agents. The Lab 8 AgentCore stack was removed. This reflects the recorded inventory at the time of the test; it is not a fresh live AWS account scan.

## 7. Overall status

- Bedrock inference and Nova model comparison: exercised.
- Bedrock Guardrails: tested against four cases.
- RAG playbook retrieval: three test cases passed after a prompt fix.
- AgentCore runtime and cross-session memory: deployed, tested and cleaned up.
- Multi-agent orchestration: partially validated.
- Prompt-injection defence: further work required.
- Redaction: improved after bypass testing, with residual leakage in the recorded test.
- Local SOC security test suites: 64 confirmed passing before the excluded Lab 29 suite.
- AWS resource cleanup: reported complete in the recorded Sydney inventory.

**Scope note:** Labs 1–13 include AWS service exercises. Labs 17–28 are primarily local validation, except Lab 26's live Bedrock inference and the AWS model calls in Lab 27. This report makes no claim that all labs were deployed as AWS services.
