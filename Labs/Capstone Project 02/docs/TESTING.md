# Acceptance tests and observed results

[Project overview](../README.md) · [Illustrated walkthrough](DEPLOYMENT.md) · [Evidence index](EVIDENCE.md)

The test matrix consolidates the real December 25, 2026 AWS deployment evidence. It is meant for quick review, not a second runbook: all commands, actual screenshots, videos and explanations appear in their chronological context in the **[illustrated deployment and validation guide](DEPLOYMENT.md)**.

"Passed" means the observed result met the stated test objective. Intentionally blocked inputs, injected faults and rejected requests are successful security/recovery tests, not evidence of a broken overall project.

## Foundation and reliability

| ID | Requirement / scenario | Expected | Actual observed result | Evidence | Status |
|---|---|---|---|---|---|
| F00 | Successful foundation deployment | Stack ready | Initial rollback followed by corrected deployment and successful resource creation | [Deployment](DEPLOYMENT.md#deploy-the-foundation-stack) | Pass |
| F01 | Unsigned API submission | Authorization denial | HTTP 403; unsignedRejected true | [API check](DEPLOYMENT.md#f01-and-f02-api-authorization-and-purchase-order) | Pass |
| F02 | Signed clean PDF | Upload and extraction | HTTP 204 upload; COMPLETED; 2 pages, 90 lines | [Purchase order](DEPLOYMENT.md#f01-and-f02-api-authorization-and-purchase-order) | Pass |
| F03 | JPEG processing | Extract image text | COMPLETED; 1 page, 31 lines | [Receipt](DEPLOYMENT.md#f03-jpeg-receipt-processing) | Pass |
| F04 | Invalid document | Non-retryable validation failure | FAILED; ValidationFailure at VALIDATE_OR_START; retry rejected; SNS and general alarm | [Invalid PDF](DEPLOYMENT.md#f04-invalid-document-validation) | Pass |
| F05 | Controlled workflow fault | Retryable failure, same document recovery | InjectedFailure; workflow retry path and SNS/CloudWatch alerts; completed on attempt 2 after repair | [Workflow retry](DEPLOYMENT.md#f05-controlled-workflow-fault-and-application-retry) | Pass |
| F06 | Controlled dispatcher fault | Exhaust SQS receives, DLQ alarm; redrive after repair | Source message in flight, DLQ visible 1; moved after flag reset; invoice COMPLETED, attempt 1, 1 page/48 lines; queues empty | [DLQ recovery](DEPLOYMENT.md#f06-controlled-dispatcher-fault-and-dlq-redrive) | Pass |
| O00 | Notification subscription | Confirmed delivery channel | SNS email subscription confirmed | [SNS configuration](DEPLOYMENT.md#configure-sns-alert-delivery) | Pass |

## Malware protection

| ID | Requirement / scenario | Expected | Actual observed result | Evidence | Status |
|---|---|---|---|---|---|
| S01 | Scoped malware protection | ACTIVE for incoming/; tagging enabled | ACTIVE, object tagging ENABLED | [Plan activation](DEPLOYMENT.md#s01-enable-the-malware-protection-plan) | Pass |
| S02 | Clean incident report | Continue after clean scan | COMPLETED, NO_THREATS_FOUND, 1 page, 45 lines; scan metric visible | [Clean scan](DEPLOYMENT.md#s02-clean-document-passes-screening) | Pass |
| S03 | Benign EICAR signature | Block processing | FAILED, THREATS_FOUND, MalwareDetected at MALWARE_SCAN, retryable false | [EICAR](DEPLOYMENT.md#s03-and-s04-eicar-detection-and-s3-read-denial) | Pass |
| S04 | Read restriction | Deny blocked S3 object read | THREATS_FOUND tag; HeadObject HTTP 403 | [Storage denial](DEPLOYMENT.md#s03-and-s04-eicar-detection-and-s3-read-denial) | Pass |
| S05 | Security event alert | Dedicated malware-specific SNS plus general workflow alarm | Both emails received | [Security alert](DEPLOYMENT.md#s05-malware-security-notification-and-workflow-alarm) | Pass |

## Employee portal and authorization

| ID | Requirement / scenario | Expected | Actual observed result | Evidence | Status |
|---|---|---|---|---|---|
| P00 | Upgrade existing stack | Portal ready with CloudFront and hosted Cognito login | UPDATE_COMPLETE; portal sign-in page reachable | [Portal deployment](DEPLOYMENT.md#deploy-and-publish-the-portal) | Pass |
| P01 | Administrator-created employee | Force initial password change and enter own workspace | Synthetic employee created; first sign-in completed; empty signed-in dashboard | [Employee account](DEPLOYMENT.md#p01-provision-the-first-synthetic-employee) | Pass |
| P02 | Portal PDF processing | Clean screening and extraction | Two completed purchase-order submissions; demonstrated sample 2 pages, 90 lines | [PDF recording](../evidence/videos/01-clean-purchase-order.mp4) · [Walkthrough](DEPLOYMENT.md#p02-and-p03-clean-pdf-and-jpeg) | Pass |
| P03 | Portal JPEG processing | Clean screening and extraction | Completed receipt, 1 page, 31 lines | [JPEG recording](../evidence/videos/02-clean-receipt.mp4) · [Walkthrough](DEPLOYMENT.md#p02-and-p03-clean-pdf-and-jpeg) | Pass |
| P04 | EICAR through portal | Block and notify; no retry | Threat detected / blocked, THREATS_FOUND, MalwareDetected, non-retryable; SNS security email | [Portal malware test](DEPLOYMENT.md#p04-portal-malware-blocking) | Pass |
| P05 | Clean scan with invalid input | Validation error distinct from malware | NO_THREATS_FOUND then ValidationFailure; no retry; processing failure email | [Invalid PDF](DEPLOYMENT.md#p05-clean-scan-but-failed-document-validation) | Pass |
| P06 | Dashboard state | Five terminal submissions | 5 total, 0 in progress, 3 completed, 2 failed/blocked | [Final workspace](DEPLOYMENT.md#p06-review-the-complete-employee-workspace) | Pass |
| P07 | Second employee isolated list | New account initially sees no original employee documents | Finance starts with 0, then completes own 1-page, 48-line invoice | [Finance workspace](DEPLOYMENT.md#p07-provision-and-authenticate-the-finance-employee) | Pass |
| P08 | Direct API authorization | Own record allowed; foreign metadata, results and source denied | HTTP 200 own; HTTP 404 on all three tested finance routes; original user still has 5 | [API ownership check](DEPLOYMENT.md#p08-verify-the-first-employees-workspace-and-api-permissions) | Pass |
| P09 | Original, text and JSON downloads | Completed-document outputs retrieved | Download workflow, sample PDF/image and text/JSON inspection demonstrated; not every file independently opened | [Download evidence](DEPLOYMENT.md#p09-retrieve-originals-and-extraction-results) | Pass for demonstrated workflow |

## Operations and verification scope

| ID | Requirement / scenario | Expected | Actual observed result | Evidence | Status |
|---|---|---|---|---|---|
| O01 | Operational metrics and alerts | Metrics, alarms, and notifications observable | Scan metric, workflow and DLQ alarms, SNS emails; four alarms OK at one checkpoint | [Monitoring](DEPLOYMENT.md#o01-application-overview-and-alarm-health) | Pass |
| C01 | Cleanup | Delete/inspect stack resources and review delayed billing | No teardown or billing-zero evidence available | [Cleanup instructions](CLEANUP.md) | Not verified |
| L01 | Local implementation validation | Mock tests and static checks pass | 13 foundation + 18 security upgrade + 27 portal tests passed; templates rebuilt and matched | [Validation record](VALIDATION.md) | Pass — local only |

No production certification, distributed tracing, broad penetration testing, load testing, verified billing total, or completed cleanup is claimed. The EICAR sample is a harmless standard signature, not real malware. All identities and business documents used in this project are synthetic.

[Continue to security controls](SECURITY.md) · [Operations](OPERATIONS.md) · [Cleanup](CLEANUP.md)
