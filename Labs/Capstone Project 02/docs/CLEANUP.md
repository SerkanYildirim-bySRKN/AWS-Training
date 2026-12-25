# Cleanup and post-deletion verification

**Destructive:** Do this only when finished with this specific lab and after preserving all evidence and documents you need. Do not delete unrelated buckets, users, policies, or stacks. Deleting CloudShell directories or closing the browser does not stop AWS billing.

1. Sign out of both synthetic Cognito accounts; stop submissions and allow outstanding presigned upload URLs and access-token sessions to expire (up to 30 minutes for the configured portal access token). Confirm no workflows are running and both intake/DLQ queues are empty; resolve failed test switches. If there are pending messages, investigate, do not blindly purge.
2. Privately inspect stack inventory and outputs. Keep any needed originals, results, screenshots and logs before teardown. Do not publish inventory with account IDs or live endpoints.
3. In the **final portal version** directory run the cleanup script in preview mode and read its inventory. Review each bucket belongs to this stack. It refuses unsafe state and validates expected ownership.
```bash
cd "$PROJECT_DIR/infrastructure/docflow-enterprise-portal"
export AWS_DEFAULT_REGION=us-east-1
python3 scripts/cleanup.py
```
4. If there are outstanding multipart uploads in the project's own buckets, inspect them with `aws s3api list-multipart-uploads --bucket "$BUCKET"`, and abort only confirmed lab uploads using the bucket, key and upload ID. The input lifecycle aborts incomplete multipart uploads after one day; do not rely on that for immediate deletion. The cleanup script removes object versions and delete markers from stack-owned input/output/site buckets; retained external files are not included.
5. After reviewing the destructive plan, run:
```bash
python3 scripts/cleanup.py --confirm
```
6. Wait for CloudFormation deletion. If blocked by nonempty or retained dependencies, read stack events and fix only stack-owned resources. CloudFront disable/delete propagation can take time.
7. Independently verify the stack is absent/deleted, the three owned buckets and CloudFront distribution are gone, GuardDuty malware plan absent, Cognito pool/domain absent, SQS queues absent, DynamoDB table absent, Step Functions/Lambda/API Gateway gone, alarms and SNS topic removed, and any retained log groups or artifacts explicitly reviewed. Check other regions for resources you created separately; the cleanup script is scoped to this project.
8. Review Billing → Bills/Cost Explorer later for delayed charges. Cleanup does not reverse previously accrued fees.

No teardown was performed when this package was built, and deletion was not demonstrated in the supplied evidence. A running AWS account must be checked by its owner.
