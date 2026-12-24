# Cleanup and retention runbook

[← Project README](../README.md)

> [!CAUTION]
> Cleanup was **not performed** during the documented implementation. The stack was retained for presentation. The following is an approved-teardown procedure, not a record of resources already deleted. Deletion is destructive and can remove access to the application, logs and encrypted data.

## Before deletion

1. Identify the intended AWS account, `us-east-1` stack and any unrelated resources. Verify that the team no longer needs the application. Save required screenshots, exports, logs and data according to the team's retention policy. Avoid placing credentials, raw logs or personal data in GitHub.
2. Record the stack outputs and identify the table, attachment bucket, audit bucket and both KMS key ARNs. Export or retain required records and encrypted objects; do not schedule key deletion while they are needed.
3. If `CloudFrontOriginSecurityGroupId` has ever been set to the service-managed origin SG, review a change set to reset the parameter to blank and allow the template to release that SG reference before deletion. In the documented deployment it remained blank, so this update is not required. Do not change a functioning origin unnecessarily.

## Delete the infrastructure

Use CloudFormation, not manual EC2 termination. Auto Scaling replaces terminated EC2 instances when desired capacity remains positive. After approval, select the intended stack and choose Delete. Monitor events until the stack reaches `DELETE_COMPLETE`. CloudFront distribution/VPC origin cleanup may take time; do not delete shared service-managed resources manually while still associated. If deletion fails, review dependency errors and follow service-specific procedures before retrying. Verify unrelated stacks, WAF ACLs, trails and shared resources are untouched.

## Retained resources

| Logical resource | Retention behavior | Follow-up |
| --- | --- | --- |
| `TicketsTable` | Retain on delete/replacement | Decide whether to keep/export or delete table and backups. |
| `AttachmentsBucket` | Retain | Decide on object retention; versioned buckets require versions and delete markers to be removed before bucket deletion. |
| `AuditBucket` | Retain if trail enabled | Preserve required audit logs and validation files before deletion. |
| `DataKey` | Retain | Keep accessible while any ticket or attachment encrypted with it is needed. |
| `AuditKey` | Retain if trail enabled | Keep accessible while encrypted audit logs are needed. |

Retained buckets are no longer managed by the removed stack; their stack-managed bucket policies may be deleted, so review access controls, public access blocks and retention after deletion. KMS key deletion is scheduled and can make encrypted data permanently unreadable; review dependencies and only schedule when explicitly authorized. See [CloudFormation DeletionPolicy](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-attribute-deletionpolicy.html).

## Final cost and state checks

Verify project EC2/ASG, ALB, NAT gateways, EIPs, CloudFront distribution/origin, WAF ACLs, log groups, SNS resources and CloudTrail have been deleted where expected. Check retained table, backups, object versions, audit storage, KMS keys and the independently configured AWS budget. Review Billing/Cost Explorer after usage data updates; `DELETE_COMPLETE` does not guarantee zero costs when retained or external resources exist. Keep a record of retained resource owners and intended deletion dates.
