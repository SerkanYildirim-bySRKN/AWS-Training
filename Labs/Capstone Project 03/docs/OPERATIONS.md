# Operational considerations

[Project overview](../README.md)

The demonstrated deployment was retained for validation. Current live state and charges must be reviewed before making operational changes.

## Security review

Use the identified employee, document, action, outcome, timestamp and event ID in an approved notification. Correlate these with CloudWatch's pseudonymous principal reference, document identifier and relevant server-side decisions. Review current classification and entitlement before considering a policy change. Avoid exposing document contents or credentials in investigation records.

The following is the Logs Insights query pattern used to review publication outcomes. Choose the authorized API log group in CloudWatch.

```sql
fields @timestamp, principalRef, event, action, outcome, alertId
| filter event in ["confidential_alert_published", "confidential_alert_publish_failed"]
| sort @timestamp desc
| limit 30
```

The notification audience must be authorized to see employee names and filenames. Lambda authorization must not be weakened to resolve a notification error.

## Lifecycle and cost decisions

- Keep Macie discovery deliberately scoped to approved objects. Broader or recurring discovery changes coverage, cost and review requirements.
- Preserve security evidence in private storage; establish retention based on business requirements. Review S3 version retention, CloudTrail logs, CloudWatch ingestion/storage, KMS key usage, Lambda rendering and SNS/SQS delivery costs.
- Treat the audit and discovery evidence repositories as separate dependencies. Review KMS key usage and evidence access before any removal.
- Use a measured rollback or migration plan for security changes; never delete or downgrade the existing DocFlow platform as part of unrelated Sentinel cleanup.
- For a larger deployment, design durable event delivery, retry monitoring, deduplication or rate control for page-based notifications and an approved recipient policy.

## Future scope

Broader cloud threat detection, response orchestration, investigation lifecycle, production readiness and recovery are not final acceptance claims for Sentinel. They are candidates for a dedicated incident-response and recovery capstone.
