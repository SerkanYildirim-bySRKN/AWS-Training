# Architecture

![Overview](../architecture/overview.png)

The same stack evolves through foundation, malware-protection upgrade, and final employee portal; the diagram shows the final state. CloudFormation manages the application infrastructure. AWS resources are regional in us-east-1, with CloudFront as the global edge. There is no provisioned VPC/NAT, EC2 or RDS component.

## Request and data paths

1. Employee browser fetches static UI over HTTPS from CloudFront, which reads the private S3 site bucket via Origin Access Control (OAC). Site assets are not an S3 public website.
2. Cognito hosted login signs in administrator-created users with OAuth authorization-code flow and PKCE S256. Portal calls HTTP API using access token and dedicated scope. The separate operator client signs IAM requests.
3. API Lambda creates document metadata in DynamoDB and returns a short-lived presigned S3 POST. The browser sends the file directly to private input storage under `incoming/<documentId>/...`.
4. S3 notifies the SQS intake queue; EventBridge delivers upload events used by GuardDuty Malware Protection for S3. GuardDuty applies a scan-result tag. Dispatcher Lambda starts Step Functions Standard execution and the worker checks the scan status for the exact version before reading.
5. Only clean files can proceed. Lambda validates supported format, orchestrates asynchronous Textract, collects pages and text, and writes extracted JSON/TXT in the private output bucket. DynamoDB tracks status, attempt, scan information and result metadata.
6. The portal queries the owner's index and enforces individual document ownership. Completed clean records expose time-limited source/result downloads (subject to bucket policies). Blocked or failed records have no extraction download workflow.
7. CloudWatch captures logs, metrics and alarms; SNS carries application and alarm emails. Source queue retries and a DLQ permit operator recovery; Step Functions retry and application retry serve different failure boundaries.

## Diagrams

- [Document processing](../architecture/processing.png): scan gate, reliable orchestration, outputs.
- [Secure portal access](../architecture/security.png): CloudFront OAC, Cognito JWT, IAM and owner-bound metadata.
- [Reliability and observability](../architecture/reliability.png): queue recovery, retry, alarms and SNS.
- [Interactive architecture](../architecture/index.html): click each service for role and configuration.

Service references are logical, not a claim of complete networking topology or every IAM permission. [Security](SECURITY.md) covers trust and limitations; source templates are authoritative.
