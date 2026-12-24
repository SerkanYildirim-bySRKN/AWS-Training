# Architecture design and decisions

[← Project README](../README.md)

## Scope and requirements

I designed a restricted, single-Region, multi-AZ IT service management demo for synthetic data. The architecture was intended to remain serviceable through one application-server failure, not to meet a formal availability SLA or a multi-Region disaster recovery objective. I separated the edge, compute, data and management planes so that each component could evolve independently.


<p align="center"><img src="../architecture/solution-architecture.svg" alt="CloudOps Enterprise | AWS solution architecture" width="1000"></p>

[Mermaid source](../architecture/solution-architecture.mmd) · [SVG image](../architecture/solution-architecture.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#solution-architecture)

## Architecture decision record

| Decision | Why I selected it | Trade-off / alternative |
| --- | --- | --- |
| CloudFormation instead of manual provisioning | Declarative dependencies, parameters and repeatability | Template maintenance and service quotas; manual configuration not needed for each deployment. Terraform/CDK are possible alternatives, not used here. |
| CloudFront VPC origin + internal ALB | Private origin, global WAF and controlled HTTPS | HTTP within the VPC, CloudFront provisioning dependencies; API Gateway or public ALB would be different designs. |
| EC2 ASG across two AZs | Demonstrated bootstrapping, load balancing, host replacement and target tracking | OS maintenance and startup time; ECS/Fargate or Lambda could reduce host management in a different implementation. |
| DynamoDB on-demand | Simple ticket key and status-time access pattern | No relational joins; GSI eventual consistency, query pagination limit; RDS would suit relational reporting requirements. |
| S3 separate from ticket data | Private object storage, versioning, lifecycle and encryption | Metadata and objects are not a distributed transaction; compensating deletion is best-effort. |
| Per-AZ NAT | AZ-specific egress for package repositories and public APIs | Two hourly gateways, EIPs and processing costs. Gateway endpoints avoid NAT for eligible S3/DynamoDB requests. |
| WAF managed group Count | Observe rule behavior before enabling enforcement | Only IP restriction and rate limit enforce blocking; no full malicious-traffic tests. |
| Separate application/audit KMS keys | Separate encryption purposes and policy boundaries | Key management, retained data and cost obligations. |
| Session Manager | Identity-based administration without inbound SSH | Requires SSM connectivity, instance policy and authorized operator. |

## Networking and traffic flows


<p align="center"><img src="../architecture/networking.svg" alt="Networking | two Availability Zones" width="1000"></p>

[Mermaid source](../architecture/networking.mmd) · [SVG image](../architecture/networking.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#networking)

The public route table sends default IPv4 traffic to the internet gateway. Each private route table sends default traffic to its AZ's NAT gateway. The two gateway endpoints add S3 and DynamoDB service-prefix routes to the private route tables. They are routing constructs, not proxy servers. The ALB is internal, located in the two private subnets. The WAFs are associated with CloudFront and ALB, not standalone network appliances. CloudFront uses a service-managed VPC origin, which provides private connectivity to the origin.

The template permits ALB HTTP ingress using the AWS-managed CloudFront origin-facing IPv4 prefix list, or conditionally a specific CloudFront service-managed SG. The former was deployed. EC2 accepts TCP 8000 only from the ALB SG. Application and ALB SG egress use the default allowed outbound policy; no custom restrictive NACL was demonstrated. NAT supports bootstrap, public API access and Session Manager connections; it is not part of the inbound application flow.

Evidence: [022 — VPC details, DNS enabled and four-subnet resource map](../images/022-step-06-vpc-details-resource-map.png) · [023 — CIDRs, subnet associations, route counts, NAT and gateway endpoint connections](../images/023-step-06-expanded-resource-map.webp) · [025 — ALB HTTP port 80 restricted to CloudFront managed prefix list](../images/025-step-06-alb-inbound-rule.webp) · [026 — EC2 TCP port 8000 restricted to ALB security group; no SSH rule](../images/026-step-06-app-inbound-rule.webp) · [029 — Private subnets, balanced AZ distribution and EC2/ELB health checks with 900-second grace period](../images/029-step-07-asg-network-health.webp) · [032 — Active internal IPv4 Application Load Balancer in two private subnets](../images/032-step-07-internal-alb.webp) · [077 — CloudFront VPC origin deployed and linked to internal ALB](../images/077-step-12-vpc-origin-resource-details.png)

## Compute and persistence


<p align="center"><img src="../architecture/compute.svg" alt="Compute | load balancing and lifecycle" width="1000"></p>

[Mermaid source](../architecture/compute.mmd) · [SVG image](../architecture/compute.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#compute)

The target group uses instance targets and probes `/health` every 20 seconds, with a five-second timeout, two healthy checks and three unhealthy checks. The probe checks the local app process, not all data services. The bootstrap checks both `/health` and `/`, which exercises the DynamoDB query. The ASG uses ELB health checks along with EC2 status checks and maintains desired capacity. Auto Scaling launch/replacement behavior depends on capacity, service permissions, networking and successful bootstrap.


<p align="center"><img src="../architecture/data-architecture.svg" alt="Data | persistence and encryption" width="1000"></p>

[Mermaid source](../architecture/data-architecture.mmd) · [SVG image](../architecture/data-architecture.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#data-architecture)

DynamoDB stores ticket fields including timestamps, status, title, priority, description and optional attachment key/name. The GSI sorts by `CreatedAt` within a status partition. S3 stores the actual file. Both application instances use the same managed services, rather than independent local datasets. The audit bucket is independent from application data. Its default encryption is SSE-S3, but CloudTrail is configured to encrypt its delivered logs with the dedicated audit key. Key rotation is enabled in both KMS resources. The data table, both buckets and both keys have retention policies on deletion and replacement.

Evidence: [035 — Active on-demand table with TicketID string partition key and PITR on](../images/035-step-08-dynamodb-settings.webp) · [036 — Warm throughput, deletion protection off, TTL off and customer-managed KMS key](../images/036-step-08-dynamodb-encryption-throughput.webp) · [038 — Active StatusCreatedIndex, TicketStatus partition key, CreatedAt sort key, ALL projection](../images/038-step-08-dynamodb-gsi.webp) · [041 — Attachment bucket SSE-KMS, Bucket Key enabled and project tags](../images/041-step-08-attachments-encryption-tags.webp) · [046 — Two enabled lifecycle rules for noncurrent versions and incomplete multipart uploads](../images/046-step-08-attachments-lifecycle.webp) · [048 — Audit bucket SSE-S3 default encryption, Bucket Key disabled and project tags](../images/048-step-08-audit-encryption-tags.webp) · [050 — CloudTrail service permissions scoped to source trail and account log path](../images/050-step-08-audit-policy-cloudtrail.webp) · [051 — Bucket owner full control condition and denial of insecure transport](../images/051-step-08-audit-policy-secure-transport.webp) · [062 — Actual uploaded object uses SSE-KMS, Bucket Key enabled, S3 Standard and CRC32](../images/062-step-09-s3-object-encryption.webp) · [095 — Multi-region CloudTrail logging, recent delivery, validation and SSE-KMS enabled](../images/095-step-14-cloudtrail-audit-logging.png)

## Application and bootstrap


<p align="center"><img src="../architecture/application-flow.svg" alt="Application | ticket lifecycle" width="1000"></p>

[Mermaid source](../architecture/application-flow.mmd) · [SVG image](../architecture/application-flow.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#application-flow)

The launch template contains the Python source and installs AL2023 dependencies using DNF and pip. The application executes under a dedicated non-login system user, with a root-owned application tree and restricted environment file. Gunicorn uses two workers on port 8000. The service restarts on failure. Package version ranges, a latest-AMI SSM parameter and outbound installation make deployment repeatable in structure but not bit-for-bit immutable. A production implementation should use pinned dependencies and versioned release artifacts or a tested AMI.

## Design boundaries and recovery

I demonstrated one server termination. This validated a successful request after losing a compute node, automatic instance launch and recovery of target health metrics. An entire AZ or simultaneous loss of both nodes was not tested. Data backups were configured (DynamoDB PITR and S3 versioning) but restore tests were not performed. Multi-AZ is not equivalent to multi-Region disaster recovery. See [Testing](TESTING.md) and [Security](SECURITY.md).
