# Validation and evidence

[Project overview](../README.md) · [Security model](SECURITY.md)

The recorded AWS verification took place December 25–26, 2026 (Pacific time) in us-east-1. Final checkpoints: Sentinel v3.3 and DocFlow integration v3.6.1. Data and employee identities are synthetic. The screenshots show actual observed results; the architecture is an explanatory representation.

## Evidence by business requirement

| Control | Observed result | Evidence |
|---|---|---|
| Management-event audit delivery | Two log objects delivered to dedicated S3 repository | [CloudTrail delivery](../evidence/02-audit-log-delivery.png) |
| Encrypted detailed-results export | Macie export configured; completed object results used for reconciliation | Configuration verification retained in private engineering records |
| Custom sensitive-data scope | Synthetic confidential pattern selected | [Identifier](../evidence/13-custom-identifier.webp) |
| DocFlow finding route | Scoped rule; genuine positive finding; action NONE | [Rule](../evidence/28-monitor-rule-pattern.webp), [finding](../evidence/42-docflow-finding-details.webp), [monitor-only notice](../evidence/43-monitor-only-notification.webp) |
| Verified classification | Three matches vs zero for the selected exact versions | [Portal classification](../evidence/50-live-docflow-classification.webp) |
| Separate employee roles | Finance and IT tested; HR configured | [Cognito groups](../evidence/60-cognito-department-groups.webp) |
| Central catalogue; differentiated access | Same confidential report, different content entitlement | [Finance](../evidence/62-finance-confidential-preview.webp), [IT](../evidence/61-it-confidential-restricted.webp) |
| Public shared regression | Normal controls for both; final download operator-confirmed | [Finance](../evidence/63-finance-public-download-controls.webp), [IT](../evidence/64-it-public-download-controls.webp) |
| Backend authorization | Ten direct checks matched policy | [Finance](../evidence/66-finance-api-authorization.webp), [IT](../evidence/65-it-api-authorization.webp) |
| Audit correlation | Preview and denial recorded under distinct pseudonymous principal references | [CloudWatch access audit](../evidence/67-cloudwatch-access-audit.webp) |
| Identified access notifications | Actual preview and restricted metadata messages received | [Finance preview](../evidence/68-finance-preview-email.webp), [IT metadata](../evidence/69-it-metadata-email.webp) |
| Forbidden confidential download | Both original-download denial notifications received | [IT](../evidence/70-it-denied-download-email.webp), [Finance](../evidence/71-finance-denied-download-email.webp) |
| Notification publication | Seven published events; no matching publication failures in selected 30 minutes | [CloudWatch publication](../evidence/72-cloudwatch-alert-publication.webp) |

## Direct API validation

| Request | Finance result | IT result |
|---|---|---|
| Metadata | 200 | 200, limited metadata |
| Original preview | 200 | 403 |
| Text preview | 200 | 403 |
| Original source download | 403 | 403 |
| Result download | 403 | 403 |

The ten checks were observed at the protected-view checkpoint before the notification-only enhancement. Later denial requests independently confirmed HTTP 403 and the new email notices for both employees. The final public download produced no new confidentiality alert, as confirmed by the operator. Live API endpoints in the direct-request screenshots are redacted.

## Evidence limits

The two classification records were completed results for selected synthetic versions analyzed only against the configured custom identifier. They yielded three and zero matches respectively. The 30-minute CloudWatch result is not a guaranteed long-term delivery rate.

Historical local engineering tests at the final DocFlow checkpoint reported 118 passing tests, including authorization, rendering and notification behavior; the earlier Sentinel checkpoint reported 24 passing tests. Tests and exact deployment artifacts remain in the separate private engineering edition. The live UI and direct API tests were manually exercised; this is not a claim of automated browser coverage or production security assurance.

The public portfolio excludes interim troubleshooting screenshots, routine CloudShell confirmations, private implementation history, and live deployment packages.
