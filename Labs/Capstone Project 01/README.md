<p align="center"><a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2001/assets/project-banner.svg"><img src="assets/project-banner.svg" alt="CloudOps Enterprise — AWS architecture capstone" width="1100"></a></p>

# AITS — CloudOps Enterprise | AWS Cloud Architecture

**Awesome IT Support (AITS) | Infrastructure as Code · Secure Multi-AZ Application · Operational Resilience**

I designed and implemented CloudOps Enterprise, a centralized IT service request and incident management application hosted on AWS. The project addressed a practical requirement: provide a reliable service desk interface that could create, retrieve, update and manage support tickets and their file attachments without making application servers publicly accessible.

I automated the infrastructure with AWS CloudFormation rather than manually provisioning each resource. I then validated the application, networking, persistent storage, encryption, operational controls and automatic recovery through a controlled EC2 termination exercise. The environment used synthetic test data; it was not intended to handle production or customer information.

| Deployment snapshot | Result |
| --- | --- |
| Region | `us-east-1` (N. Virginia) |
| Availability Zones | `us-east-1a` and `us-east-1b` |
| CloudFormation | **59 resources**, 18 outputs; `CREATE_COMPLETE` |
| Compute | 2 private `t3.small` instances at steady state; maximum 6 |
| Application | Ticket creation, attachments, download and status update verified |
| Resilience | Single-instance termination, continued ticket creation and automatic replacement verified |
| Operations | CloudWatch metrics and alarms, CloudTrail log delivery, SNS subscription confirmed |
| Resource state | Deployed at the end of the exercise; teardown not performed |

## Contents

- [01. Project objectives and architecture planning](#01-project-objectives-and-architecture-planning)
- [02. AWS solution architecture](#02-aws-solution-architecture)
- [03. Infrastructure as Code](#03-infrastructure-as-code)
- [04. Networking architecture](#04-networking-architecture)
- [05. Compute and load balancing](#05-compute-and-load-balancing)
- [06. Data architecture](#06-data-architecture)
- [07. Security architecture](#07-security-architecture)
- [08. Application implementation](#08-application-implementation)
- [09. Functional testing](#09-functional-testing)
- [10. High availability and recovery](#10-high-availability-and-recovery)
- [11. Monitoring and auditing](#11-monitoring-and-auditing)
- [12. Cost optimization](#12-cost-optimization)
- [13. Deployment and cleanup](#13-deployment-and-cleanup)
- [14. Results and future enhancements](#14-results-and-future-enhancements)

**Supporting documents:** [Architecture](docs/ARCHITECTURE.md) · [Deployment](docs/DEPLOYMENT.md) · [Testing](docs/TESTING.md) · [Security](docs/SECURITY.md) · [Cost optimization](docs/COST-OPTIMIZATION.md) · [Cleanup](docs/CLEANUP.md) · [Evidence index](docs/EVIDENCE.md) · [Mermaid diagrams](docs/DIAGRAMS.md) · [Presentation notes](docs/DEMO.md)

---

## 01. Project objectives and architecture planning

I planned a multi-tier service desk application with a restricted public entry point, private compute resources, independent data storage and automated operational controls. I treated server instances as replaceable application workers rather than permanent storage systems.

| Requirement | Design decision | Rationale |
| --- | --- | --- |
| Controlled remote access | CloudFront, HTTPS-only viewer policy and global WAF | Expose one controlled edge entry point; restrict viewer IPv4 addresses and abusive request rates. |
| High availability | Two AZs, internal ALB, EC2 Auto Scaling | Distribute application traffic across independent AZs and restore capacity automatically after a failure. |
| Private networking | Private application subnets, no public EC2 IP, no inbound SSH | Reduce direct network exposure. Use NAT for required outbound access. |
| Durable application state | DynamoDB and S3 | Keep ticket records and file attachments independent of EC2 lifecycle. |
| Security and auditing | IAM roles, KMS, security groups, Session Manager, WAF and CloudTrail | Use service identities and scoped access, encrypt data and retain audit evidence. |
| Operational visibility | CloudWatch metrics, logs, alarms, VPC Flow Logs and SNS | Detect infrastructure issues and configure email alerting. |
| Repeatability | CloudFormation YAML and EC2 User Data | Recreate network, services and application consistently without a manual provisioning sequence. |

I chose EC2 rather than a managed container or serverless compute service because the project was intended to demonstrate launch templates, operating-system bootstrapping, health checks and Auto Scaling. DynamoDB fit the application's simple key-based ticket access patterns. A relational database and an always-running database instance were unnecessary for this workload. Two NAT gateways increased baseline cost, but avoided a single shared NAT dependency across AZs.

## 02. AWS solution architecture

The diagram illustrates the deployed topology, including the request path, regional data services and management plane. Focused diagrams in the following sections separate application traffic from network egress, encryption and operational associations.

<p align="center"><img src="../../assets/AITS-AWS-Architecture.gif" alt="AITS AWS architecture — animated request, data and recovery flows" width="1000"></p>

**[Launch the Interactive Architecture Explorer](https://serkanyildirim-bysrkn.github.io/AWS-Training/assets/AITS-Architecture-Explorer.html)**

Select any infrastructure component to inspect its purpose, actual configuration, access controls and connected services. The explorer includes dark and light themes and four architecture views. It documents the configured infrastructure; the animated flows are illustrative rather than live monitoring.

[Official AWS icon diagrams](architecture/official-aws-icons/README.md) · [Static overview](architecture/official-aws-icons/overview.svg) · [Video walkthrough](../../assets/AITS-AWS-Architecture.mp4) · [Mermaid source](architecture/solution-architecture.mmd) · [Detailed topology SVG](architecture/solution-architecture.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#solution-architecture)

The interactive link becomes available once GitHub Pages is enabled for the repository. For offline access, download [the HTML file](../../assets/AITS-Architecture-Explorer.html) and open it in a browser.


The viewer connects to CloudFront over HTTPS. The global WAF evaluates the request before CloudFront forwards allowed traffic to the VPC origin. The internal ALB uses HTTP on port 80 and distributes requests to private EC2 targets on port 8000. The application uses the instance role to access DynamoDB and S3 through gateway endpoints. NAT provides outbound access for bootstrap packages and public AWS APIs such as Systems Manager. CloudWatch and CloudTrail provide operational and audit visibility, independently of the application request path.

> [!IMPORTANT]
> HTTPS terminates at CloudFront. The private origin and target connections are HTTP, not end-to-end TLS. This is a restricted synthetic-data demonstration, not a production ITSM security model.

## 03. Infrastructure as Code

I used a declarative CloudFormation template to create the VPC, routing, security controls, compute, storage, edge distribution and operational services as a single stack. This approach reduced manual configuration differences, made dependencies explicit and provided reusable outputs. The template is included unchanged in [infrastructure/AITS-CloudOps-Enterprise-V3.1-VPCOrigin.yaml](infrastructure/AITS-CloudOps-Enterprise-V3.1-VPCOrigin.yaml).

<p align="center"><img src="architecture/cloudformation.svg" alt="Infrastructure as Code | deployment flow" width="1000"></p>

[Mermaid source](architecture/cloudformation.mmd) · [SVG image](architecture/cloudformation.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#cloudformation)


| CloudFormation mechanism | Purpose in my design |
| --- | --- |
| Parameters and Rules | Supply authorized IPv4 CIDRs, two distinct AZs, instance type, optional trail and alerts. |
| `Ref`, `Fn::GetAtt`, `Fn::Sub` | Resolve generated names, ARNs and runtime configuration without hardcoding account-specific values. |
| Conditions and `Fn::If` | Control optional regional WAF, trail, email and origin security group selection. |
| `DependsOn` | Ensure network routes, endpoints and listener exist before compute bootstrapping; establish origin prerequisites. |
| `CreationPolicy` / `cfn-signal` | Require two successful bootstrap signals within 25 minutes during stack creation. |
| `UpdatePolicy` | Configure rolling replacement, one instance per batch, with resource signals. |
| `DeletionPolicy` / `UpdateReplacePolicy` | Retain the data table, S3 buckets and KMS keys. |
| Outputs | Provide endpoint and resource references for verification and administration. |

I created a standard change set, reviewed its 59 resource additions, checked the supported AWS-managed validation results and executed it. CloudFormation reached `CREATE_COMPLETE` with 59 resources and 18 outputs. No dedicated CloudFormation service role was selected. The successful creation state demonstrated provisioning; subsequent application testing established functional behavior separately.

<table><tr><td align="center"><a href="images/012-step-05-change-set-ready.webp"><img src="images/012-step-05-change-set-ready.webp" alt="Screenshot 012: Standard change set ready for execution with 59 resource additions." width="960"></a></td></tr></table>

**Screenshot 012:** Standard change set ready for execution with 59 resource additions.

<br/>

---


<table><tr><td align="center"><a href="images/017-step-05-resources-complete-01.webp"><img src="images/017-step-05-resources-complete-01.webp" alt="Screenshot 017: Stack CREATE_COMPLETE and resource inventory (part 1)." width="960"></a></td></tr></table>

**Screenshot 017:** Stack CREATE_COMPLETE and resource inventory (part 1).

<br/>

---


See the [deployment guide](docs/DEPLOYMENT.md) for parameters, prerequisites, reproducible instructions and the full resource inventory.

## 04. Networking architecture

I created an IPv4 VPC with DNS support and hostnames enabled. Each AZ contained one public subnet for NAT egress and one private application subnet. The internal ALB and EC2 instances used both private subnets.

<p align="center"><img src="architecture/networking.svg" alt="Networking | two Availability Zones" width="1000"></p>

[Mermaid source](architecture/networking.mmd) · [SVG image](architecture/networking.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#networking)


| Network | Availability Zone | CIDR | Routing |
| --- | --- | --- | --- |
| VPC | Regional | `10.0.0.0/16` | Local VPC routing |
| Public A | us-east-1a | `10.0.1.0/24` | Default → internet gateway |
| Public B | us-east-1b | `10.0.2.0/24` | Default → internet gateway |
| Private A | us-east-1a | `10.0.3.0/24` | Default → NAT A |
| Private B | us-east-1b | `10.0.4.0/24` | Default → NAT B |

The public subnets shared a public route table. Each private subnet used its own NAT gateway and route table, with gateway endpoint routes for S3 and DynamoDB. The gateway endpoints allowed eligible regional service traffic to avoid NAT processing. The Internet Gateway was attached to the VPC for the public routes and CloudFront VPC origin prerequisite; it did not give the private instances public IP addresses. VPC Flow Logs were configured to capture accepted and rejected traffic metadata in CloudWatch Logs.

<table><tr><td align="center"><a href="images/023-step-06-expanded-resource-map.webp"><img src="images/023-step-06-expanded-resource-map.webp" alt="Screenshot 023: CIDRs, subnet associations, route counts, NAT and gateway endpoint connections." width="960"></a></td></tr></table>

**Screenshot 023:** CIDRs, subnet associations, route counts, NAT and gateway endpoint connections.

<br/>

---


## 05. Compute and load balancing

I used an internal Application Load Balancer, an instance target group, an EC2 launch template and an Auto Scaling group. The launch template specified Amazon Linux 2023, an encrypted root volume, IMDSv2, an IAM instance profile, no public IPv4 address and a bootstrapping script. This made the compute layer replaceable.

<p align="center"><img src="architecture/compute.svg" alt="Compute | load balancing and lifecycle" width="1000"></p>

[Mermaid source](architecture/compute.mmd) · [SVG image](architecture/compute.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#compute)


| Setting | Deployed configuration |
| --- | --- |
| Instance | `t3.small`, AL2023 x86_64, 10 GiB encrypted gp3 root |
| Auto Scaling | Minimum 2, desired 2, maximum 6 |
| Scaling policy | CPU target tracking, 50% average utilization, scale-in enabled |
| Health checks | EC2 and ELB; 900-second grace period |
| Instance warmup | 180 seconds |
| ALB | Internal IPv4, HTTP listener port 80 |
| Target group | HTTP port 8000, instance targets, `/health` → HTTP 200 |
| Health thresholds | 20-second interval, 5-second timeout, 2 healthy / 3 unhealthy checks |
| Deregistration delay | 30 seconds |

I verified two running EC2 instances across separate AZs, neither with a public IP address, and two healthy ALB targets. Auto Scaling had a separate CPU target-tracking policy for elasticity. I later tested automatic recovery rather than workload-driven scale-out.

<table><tr><td align="center"><a href="images/028-step-07-asg-capacity-launch-template.webp"><img src="images/028-step-07-asg-capacity-launch-template.webp" alt="Screenshot 028: Auto Scaling at desired capacity 2; minimum 2, maximum 6; launch template v1." width="960"></a></td></tr></table>

**Screenshot 028:** Auto Scaling at desired capacity 2; minimum 2, maximum 6; launch template v1.

<br/>

---


<table><tr><td align="center"><a href="images/034-step-07-target-group-health.webp"><img src="images/034-step-07-target-group-health.webp" alt="Screenshot 034: HTTP:8000 target group with /health, success code 200 and two healthy targets." width="960"></a></td></tr></table>

**Screenshot 034:** HTTP:8000 target group with /health, success code 200 and two healthy targets.

<br/>

---


## 06. Data architecture

I separated ticket records and file objects from the application servers. The data services persisted independently of the compute lifecycle, allowing any healthy application instance to serve the same ticket records and attachments.

<p align="center"><img src="architecture/data-architecture.svg" alt="Data | persistence and encryption" width="1000"></p>

[Mermaid source](architecture/data-architecture.mmd) · [SVG image](architecture/data-architecture.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#data-architecture)


| Resource | Configuration | Purpose |
| --- | --- | --- |
| DynamoDB | On-demand; string partition key `TicketID`; PITR enabled | Persistent ticket records without managing database servers |
| `StatusCreatedIndex` | Partition `TicketStatus`; sort `CreatedAt`; ALL projection | List up to 50 most recent matching tickets efficiently |
| Attachment S3 bucket | Private, versioned, bucket owner enforced, SSE-KMS, S3 Bucket Key | Securely retain attachments under `attachments/<TicketID>/<filename>` |
| Lifecycle | Noncurrent versions expire after 30 days; incomplete multipart uploads aborted after 7 days | Limit unused storage accumulation |
| Data KMS key | Customer-managed, rotation enabled | Encrypt DynamoDB and attachment objects |
| Audit S3 bucket | Versioned, private, SSE-S3 default; CloudTrail explicitly uses audit KMS key | Separate audit storage and encryption boundary |

The application's status list used a GSI query instead of scanning the full table. GSI reads are eventually consistent, so a just-written status may take a short time to appear in the list. Attachment metadata was stored on the ticket item, not the file contents. I verified actual ticket persistence, uploaded object size and object-level SSE-KMS encryption rather than relying solely on bucket defaults.

<table><tr><td align="center"><a href="images/038-step-08-dynamodb-gsi.webp"><img src="images/038-step-08-dynamodb-gsi.webp" alt="Screenshot 038: Active StatusCreatedIndex, TicketStatus partition key, CreatedAt sort key, ALL projection." width="960"></a></td></tr></table>

**Screenshot 038:** Active StatusCreatedIndex, TicketStatus partition key, CreatedAt sort key, ALL projection.

<br/>

---


<table><tr><td align="center"><a href="images/062-step-09-s3-object-encryption.webp"><img src="images/062-step-09-s3-object-encryption.webp" alt="Screenshot 062: Actual uploaded object uses SSE-KMS, Bucket Key enabled, S3 Standard and CRC32." width="960"></a></td></tr></table>

**Screenshot 062:** Actual uploaded object uses SSE-KMS, Bucket Key enabled, S3 Standard and CRC32.

<br/>

---


## 07. Security architecture

I designed security around controlled entry, network isolation, role-based service access and encryption. The global WAF evaluated the viewer's source IPv4 address and approximate request rate; the internal origin reduced direct public exposure. The regional Web ACL added a separate managed-rule inspection layer on the ALB.

<p align="center"><img src="architecture/security.svg" alt="Security | layered request controls" width="1000"></p>

[Mermaid source](architecture/security.mmd) · [SVG image](architecture/security.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#security)


| Control | Actual configuration |
| --- | --- |
| CloudFront | Default certificate, HTTPS-only viewers, IPv6 disabled, CachingDisabled, AllViewerExceptHostHeader, all seven HTTP methods allowed |
| Global WAF | Block unapproved viewer IPs, block rate excess (2,000 requests per source IP / 5 min), managed Core Rule Set Count override; default Allow; 703 WCU |
| Regional WAF | Core Rule Set Count override; default Allow (confirmed during exercise); 700 WCU |
| ALB SG | HTTP 80 from CloudFront origin-facing managed IPv4 prefix list only |
| Application SG | TCP 8000 from ALB security group only; no SSH |
| IAM | EC2 role with scoped DynamoDB, attachment S3, KMS and log access, plus SSM management policy |
| EC2 administration | Systems Manager Session Manager, no inbound SSH; IMDSv2 required |
| S3 | Block Public Access, bucket owner enforced, deny insecure transport |

The edge rule group override changes a terminating group result to Count without necessarily causing every individual rule to run. It does not block at the group level. The actual blocking controls were the viewer IP restriction and rate-based rule. I later attempted access through a VPN and received an HTTP 403 response from CloudFront, consistent with the configured IP restriction ([Screenshot 097](images/097-waf-vpn-access-denied.png)). The exact blocking rule, VPN source IP membership and post-VPN access restoration were not independently verified. I did not perform a rate-limit load test; the earlier WAF metrics recorded 28 requests including one blocked request, but that blocking rule was also not identified. The origin SG remained restricted to the CloudFront managed prefix list, not the narrower service-managed origin SG. The current configuration was sufficient for this restricted demonstration; application login and authorization would still be required for production.

<table><tr><td align="center"><a href="images/077-step-12-vpc-origin-resource-details.png"><img src="images/077-step-12-vpc-origin-resource-details.png" alt="Screenshot 077: CloudFront VPC origin deployed and linked to internal ALB." width="960"></a></td></tr></table>

**Screenshot 077:** CloudFront VPC origin deployed and linked to internal ALB.

<br/>

---


<table><tr><td align="center"><a href="images/081-step-12-cloudfront-waf-rule-configuration.png"><img src="images/081-step-12-cloudfront-waf-rule-configuration.png" alt="Screenshot 081: Global WAF rule order, actions and capacity." width="960"></a></td></tr></table>

**Screenshot 081:** Global WAF rule order, actions and capacity.

<br/>

---


I used Session Manager to connect to both private EC2 instances and verified the operating environment, Gunicorn systemd service and local health response. I confirmed HTTP 200 through the public HTTPS endpoint and HTTP 403 when using unencrypted viewer HTTP. See [Security](docs/SECURITY.md) for detailed controls, limitations and supporting evidence.

<table><tr><td align="center"><a href="images/069-step-10-local-health-endpoint.png"><img src="images/069-step-10-local-health-endpoint.png" alt="Screenshot 069: Local /health returned HTTP 200, JSON status ok and security headers." width="960"></a></td></tr></table>

**Screenshot 069:** Local /health returned HTTP 200, JSON status ok and security headers.

<br/>

---


## 08. Application implementation

I included the Flask application in the launch template's User Data so that new EC2 instances could automatically install and configure the same application. The bootstrap process installed dependencies, created a dedicated system user, initialized a Python virtual environment, configured Gunicorn as `aits.service`, fetched the instance identifier using IMDSv2, configured CloudWatch log collection and tested both local health and the root page before sending a CloudFormation signal.

<p align="center"><img src="architecture/application-flow.svg" alt="Application | ticket lifecycle" width="1000"></p>

[Mermaid source](architecture/application-flow.mmd) · [SVG image](architecture/application-flow.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#application-flow)


| Route | Operation |
| --- | --- |
| `GET /health` | Lightweight JSON status, instance ID and region |
| `GET /` | Query the status GSI and render the most recent 50 matching tickets |
| `POST /tickets` | Validate title, description and priority; optionally upload file; conditional DynamoDB write |
| `POST /tickets/<ticket_id>/status` | Conditional status update with a new timestamp |
| `GET /tickets/<ticket_id>/attachment` | Read ticket metadata and stream the private S3 object through Flask |

The server enforced a 5 MiB **total request** limit, sanitized attachment filenames, rejected invalid input and attempted attachment cleanup if ticket creation failed after upload. The root page showed the serving instance identifier for demonstration. Credentials were obtained from the instance profile rather than embedded access keys. The application did not implement user authentication, tenant isolation, CSRF protections or malware scanning; therefore I used synthetic data only. The [extracted application source](application/app.py) is included for review; the unchanged CloudFormation template is the deployment source of truth.

## 09. Functional testing

I verified the application through the CloudFront URL rather than a direct public EC2 connection. I created two synthetic tickets, uploaded a 443-byte diagnostic attachment with the second ticket, verified the S3 object and DynamoDB metadata, downloaded the file through the application and changed the VPN ticket status to `In progress`. The updated record persisted in DynamoDB.

| Test | Observed result |
| --- | --- |
| HTTPS application and health endpoint | Successful; HTTP 200 |
| Unencrypted HTTP viewer access | HTTP 403 |
| Initial ticket creation | Ticket displayed and persisted |
| Ticket with attachment | Second ticket displayed with download link; metadata stored |
| File storage | 443-byte object under ticket-specific key; SSE-KMS observed |
| File download | Synthetic diagnostic contents matched the expected file |
| Status update | Ticket filtered under In progress; database updated |
| Separate servers | Serving instance IDs observed in both AZs |


<table><tr><td align="center"><a href="images/059-step-09-second-ticket.webp"><img src="images/059-step-09-second-ticket.webp" alt="Screenshot 059: Two Open tickets; second ticket has a Download link." width="960"></a></td></tr></table>

**Screenshot 059:** Two Open tickets; second ticket has a Download link.

<br/>

---


<table><tr><td align="center"><a href="images/065-step-09-ticket-status-dynamodb.webp"><img src="images/065-step-09-ticket-status-dynamodb.webp" alt="Screenshot 065: Updated ticket status persisted; first ticket remained Open." width="960"></a></td></tr></table>

**Screenshot 065:** Updated ticket status persisted; first ticket remained Open.

<br/>

---


Detailed evidence is linked in the [functional test report](docs/TESTING.md), including the attachment upload and download captures.

## 10. High availability and recovery

I performed a controlled instance failure to test whether the application could continue operating after a loss of compute capacity. I selected one healthy application instance in AZ A and terminated it directly through EC2, leaving the Auto Scaling group's desired capacity at two. I did not detach the instance or manually launch a replacement.

<p align="center"><img src="architecture/self-healing.svg" alt="Resilience | controlled instance termination" width="1000"></p>

[Mermaid source](architecture/self-healing.mmd) · [SVG image](architecture/self-healing.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#self-healing)


| Lifecycle event | Instance | AZ |
| --- | --- | --- |
| Original terminated | `i-038c27ce0871fa919` | us-east-1a |
| Surviving instance | `i-0b45f3d749e04e9b5` | us-east-1b |
| Automatically launched replacement | `i-0b4bc7741320d8937` | us-east-1a |

After the termination, I successfully created a new ticket (`AITS-D1FA3CF1FAE9`) through CloudFront. The application reported that it was served by the remaining AZ B instance, and the ticket appeared in the service request list. Auto Scaling launched a replacement in the vacated AZ. Its EC2 status checks were initializing in the replacement screenshot; subsequent CloudWatch metrics showed healthy target count returning from one to two and unhealthy count returning to zero. This corroborated target capacity recovery.

<table><tr><td align="center"><a href="images/090-step-13-instance-terminated.png"><img src="images/090-step-13-instance-terminated.png" alt="Screenshot 090: Original AZ A instance terminated while AZ B instance remains running." width="960"></a></td></tr></table>

**Screenshot 090:** Original AZ A instance terminated while AZ B instance remains running.

<br/>

---


<table><tr><td align="center"><a href="images/091-step-13-application-available-after-instance-termination.png"><img src="images/091-step-13-application-available-after-instance-termination.png" alt="Screenshot 091: New service request persisted and displayed after termination; served by surviving instance." width="960"></a></td></tr></table>

**Screenshot 091:** New service request persisted and displayed after termination; served by surviving instance.

<br/>

---


<table><tr><td align="center"><a href="images/092-step-13-automatic-instance-replacement.png"><img src="images/092-step-13-automatic-instance-replacement.png" alt="Screenshot 092: Auto Scaling launched a replacement instance in AZ A; status initializing." width="960"></a></td></tr></table>

**Screenshot 092:** Auto Scaling launched a replacement instance in AZ A; status initializing.

<br/>

---


<table><tr><td align="center"><a href="images/093-step-14-cloudwatch-target-health-metrics.png"><img src="images/093-step-14-cloudwatch-target-health-metrics.png" alt="Screenshot 093: CloudWatch target health metrics show a dip and recovery after controlled termination." width="960"></a></td></tr></table>

**Screenshot 093:** CloudWatch target health metrics show a dip and recovery after controlled termination.

<br/>

---


The test demonstrated automatic recovery and successful application operation after failure. It did not measure continuous availability, recovery time, load capacity, data-loss objectives or a full AZ outage. A simultaneous loss of both instances would normally trigger an attempt to launch two replacements, subject to capacity and successful bootstrapping; the application could be unavailable until a target became healthy. The independent DynamoDB and S3 resources would not be deleted by EC2 termination. I did not perform this destructive two-instance scenario.

> [!NOTE]
> Self-healing restores desired capacity; high availability allows a surviving target to continue serving requests. CPU-based elasticity is a separate capability and was configured but not load-tested.

## 11. Monitoring and auditing

I configured CloudWatch monitoring and log groups, a dashboard, VPC Flow Logs, CloudTrail audit storage and an SNS alarm topic. The observed CloudWatch metrics captured the controlled failure and recovery. The alarm list showed five alarms in OK and one low-CPU target-tracking alarm active.

<p align="center"><img src="architecture/observability.svg" alt="Operations | metrics, logs and audit" width="1000"></p>

[Mermaid source](architecture/observability.mmd) · [SVG image](architecture/observability.svg) · [Rendered Mermaid view](docs/DIAGRAMS.md#observability)


| Alarm | Observed threshold | State at final review |
| --- | --- | --- |
| Healthy targets | < 2 for 2 datapoints / 2 min | OK |
| Unhealthy targets | ≥ 1 for 2 datapoints / 2 min | OK |
| Target HTTP 5XX | ≥ 5 for 2 datapoints / 2 min | OK |
| DynamoDB write throttles | ≥ 1 for 2 datapoints / 2 min | OK |
| CPU target tracking high | > 50% for 3 datapoints / 3 min | OK |
| CPU target tracking low | < 35% for 15 datapoints / 15 min | In alarm |

The low CPU alarm indicated utilization below the scale-in threshold, not a security breach. The minimum capacity of two prevented further scale-in. The four application alarms showed an action warning before the email subscription was confirmed; I did not retest alarm action delivery. Application and flow log groups were configured with 14-day retention; agents were running, but I did not inspect delivered log streams or flow records.

<table><tr><td align="center"><a href="images/094-step-14-cloudwatch-alarms.png"><img src="images/094-step-14-cloudwatch-alarms.png" alt="Screenshot 094: Six alarm states and thresholds; scale-in alarm active and four action warnings visible." width="960"></a></td></tr></table>

**Screenshot 094:** Six alarm states and thresholds; scale-in alarm active and four action warnings visible.

<br/>

---


I verified that `AwesomeITS-trail` was actively logging, configured for multiple Regions and read/write management events. The trail showed recent log delivery on December 15, 2026, SSE-KMS enabled and log file validation enabled with a delivered validation file. I confirmed the SNS email subscription separately. CloudTrail's own SNS delivery was disabled; this was independent of the CloudWatch alarm topic. No actual CloudWatch alarm email delivery was verified after confirmation.

<table><tr><td align="center"><a href="images/095-step-14-cloudtrail-audit-logging.png"><img src="images/095-step-14-cloudtrail-audit-logging.png" alt="Screenshot 095: Multi-region CloudTrail logging, recent delivery, validation and SSE-KMS enabled." width="960"></a></td></tr></table>

**Screenshot 095:** Multi-region CloudTrail logging, recent delivery, validation and SSE-KMS enabled.

<br/>

---


<table><tr><td align="center"><a href="images/096d-step-14-sns-console-confirmed-subscription.png"><img src="images/096d-step-14-sns-console-confirmed-subscription.png" alt="Screenshot 096d: SNS console confirms the email subscription." width="960"></a></td></tr></table>

**Screenshot 096d:** SNS console confirms the email subscription.

<br/>

---


## 12. Cost optimization

I configured a $100 project budget as a cost-awareness control. The design used on-demand DynamoDB, attachment lifecycle management, S3 Bucket Keys, modest burstable instances, gateway endpoints and a bounded Auto Scaling group. I retained two NAT gateways to preserve AZ-specific egress. The budget was a monitoring mechanism, not a hard spending limit. Baseline costs continue while the stack is deployed, including EC2, NAT gateways, ALB, WAF and associated storage and operational services.

I did not calculate a final realized project cost or claim a quantified saving. See [Cost optimization](docs/COST-OPTIMIZATION.md) for cost drivers, cost/availability trade-offs and verification guidance.

## 13. Deployment and cleanup

I retained the deployed CloudFormation template unchanged and documented how to repeat the deployment with new authorized CIDRs and an optional email address. See the [deployment guide](docs/DEPLOYMENT.md) and [cleanup runbook](docs/CLEANUP.md).

> [!WARNING]
> The stack was left deployed for demonstration. Cleanup was not performed. Do not terminate EC2 instances to stop charges: Auto Scaling can replace them. Delete the intended stack only after evidence and data retention decisions are made. Five data resources (table, two buckets, two KMS keys) are retained by the template and require separate lifecycle review.

## 14. Results and future enhancements

I implemented an AWS-based service desk with a private compute tier, managed persistent storage and automated deployment. I demonstrated repeatable provisioning, application-level functionality, role-based access, encrypted storage and recovery from a controlled server failure. CloudWatch captured the change in target health, CloudTrail showed recent audit log delivery and the SNS email subscription was confirmed.

| Competency | Demonstrated evidence |
| --- | --- |
| Solutions architecture | Multi-AZ private tier, edge delivery, data layer separation |
| Infrastructure automation | Declarative CloudFormation, change set, launch template and bootstrap signals |
| Networking | VPC, subnets, routing, NAT, endpoints and security group references |
| Application engineering | Flask, Gunicorn, Boto3, ticket API and persistent files |
| Security engineering | IAM roles, HTTPS edge, WAF, KMS, SSM, restricted network access |
| Reliability engineering | Controlled termination, successful post-failure write, automatic replacement |
| Operations | Metrics, alarms, audit delivery and confirmed SNS subscription |

For a production deployment, I would add application authentication and authorization, end-to-end TLS, a narrowly scoped CloudFront service-managed origin security group, validated managed-rule blocking, full operational log and alert delivery checks, explicit recovery objectives, workload testing, dependency pinning and a repeatable CI/CD release process. I would also define audit retention, backup restore tests and appropriate data governance. These are future improvements, not claims of completed work.

The capstone's strongest result was demonstrating that the application was not tied to a specific server: the surviving instance processed a new service request while Auto Scaling restored the compute tier. Infrastructure automation and separation of persistent data made that recovery possible.

---

**Project resources:** [Template](infrastructure/AITS-CloudOps-Enterprise-V3.1-VPCOrigin.yaml) · [Application source](application/app.py) · [Architecture diagrams](docs/DIAGRAMS.md) · [Test evidence](docs/TESTING.md) · [Screenshot index](docs/EVIDENCE.md) · [Demo notes](docs/DEMO.md)

For service behavior and additional study, see [AWS technical references](docs/REFERENCES.md).
