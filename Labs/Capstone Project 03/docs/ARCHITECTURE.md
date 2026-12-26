# Architecture and design decisions

[Project overview](../README.md) · [Interactive architecture](../architecture/index.html)

Sentinel is an independent AWS security layer integrated with the existing DocFlow enterprise document platform. The scope is cloud management-event auditing, deliberate sensitive-data discovery, business document governance and monitoring of qualifying confidential activity.

## Architecture views

| View | Responsibility |
|---|---|
| [Final overview](../architecture/diagrams/overview.png) | How the existing portal, independent discovery, event processing and security operations fit together. |
| [Audit](../architecture/diagrams/audit.png) | Regional management-event records delivered to an independent private S3 repository. |
| [Data discovery](../architecture/diagrams/discovery.png) | Macie jobs, encrypted object results and scoped finding delivery. |
| [DocFlow integration](../architecture/diagrams/integration.png) | Existing malware gate and extraction workflow alongside classification reconciliation. |
| [Identity and access](../architecture/diagrams/access.png) | Department identities, document-specific entitlements, protected content and server-side authorization. |
| [Monitoring](../architecture/diagrams/monitoring.png) | Identified notifications, pseudonymous audit records and administrator review. |

The diagrams are logical architecture views. Solid lines describe requests, data, event workflows or operational telemetry; dashed lines denote security or authorization relationships, not necessarily physical network paths. Existing DocFlow worker tasks and private output storage are summarized in the integration view. The [proposed diagram](../architecture/diagrams/proposed.png) is a reconstructed planning artifact, not the final deployed topology.

## Service selection

| Service | Architectural role and rationale |
|---|---|
| AWS CloudTrail | Retain independent management-event evidence; do not conflate management events with comprehensive object access auditing. |
| Amazon S3 | Separate private repositories for audit records, original business objects and discovery results. Version identity allows a classification to be bound to the object analyzed. |
| Amazon Macie | Analyze approved S3 objects against a custom identifier. Detailed results support independent confirmation of both positive and no-match cases. |
| AWS KMS | Encrypt the detailed discovery results with a dedicated customer-managed key. Key access needs its own permissions and retention planning. |
| Amazon EventBridge | Match genuine Macie finding events by configured scope, separating sandbox and monitor-only business paths. |
| Amazon SQS | Decouple security event delivery from handler execution; queue/retry behavior requires monitoring. |
| AWS Lambda | Interpret findings in the Sentinel handler; separately evaluate business access in the DocFlow API. Keep service identities and permissions scoped. |
| Amazon DynamoDB | Retain finding records and document-specific classification and access policy. Separation avoids treating discovery output as a business grant. |
| Amazon Cognito | Retain authenticated identities and department groups; current group membership informs authorization and identified alerts. |
| Amazon API Gateway | Authenticate employee routes with the existing JWT authorizer; backend checks remain necessary for each document and requested action. |
| Amazon CloudFront | Deliver the existing DocFlow portal; updated navigation and viewer do not replace the application processing pipeline. |
| GuardDuty Malware Protection for S3 | Continue the established malware screening gate; malware classification and sensitive-data discovery address different risks. |
| AWS Step Functions, Amazon Textract | Preserve the existing asynchronous, clean-only processing and text extraction workflow from Capstone 02. |
| Amazon CloudWatch | Capture structured application activity and publication events; use Logs Insights to correlate outcomes. |
| Amazon SNS | Notify authorized security administrators through the existing security topic. A published event and actual delivery are distinct evidence. |
| AWS IAM, AWS CloudFormation | Scope service authorization and manage infrastructure changes through reviewed Infrastructure as Code. |

## Key decisions and trade-offs

- **Isolation rather than replacement.** Separate security and business deployment boundaries reduce the risk of unrelated security changes disrupting document processing.
- **Verified classification, not inferred absence.** Reconciliation uses the completed per-object result and compares the underlying key/version and analyzed size to the existing document record. An authorized operator explicitly applies the projection after reviewing it.
- **Explicit entitlement, not automatic access.** Scope, viewer group and export policy are separate from the classification. An uploader is not automatically a privileged confidential viewer.
- **Protected pages, not downloadable originals.** Server-side generation reduces routine source and result exports, at the cost of rendering latency and API work. It is not DRM.
- **Operational notifications, not full incident management.** The existing SNS topic and CloudWatch logs give direct evidence for this demonstration. Reliable large-scale aggregation, durable alert handling, broader detection, response orchestration and recovery remain future work.
