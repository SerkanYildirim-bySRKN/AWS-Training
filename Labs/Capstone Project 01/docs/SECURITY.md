# Security architecture and boundaries

[← Project README](../README.md)

## Security posture

I used a restricted IPv4 edge entry, private application infrastructure, scoped instance permissions and encrypted persistent data. The environment had no application login or tenant boundaries; it was explicitly restricted to synthetic data. Network access control is not an identity or authorization model for the application.


<p align="center"><img src="../architecture/security.svg" alt="Security | layered request controls" width="1000"></p>

[Mermaid source](../architecture/security.mmd) · [SVG image](../architecture/security.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#security)

## Edge and origin controls

| Priority | Global Web ACL rule | Behavior | Capacity |
| --- | --- | --- | --- |
| 0 | `BlockUnapprovedViewers` | Block source IPs not in the IPv4 IP set | 1 WCU |
| 1 | `ViewerRateLimit` | Block over approximate 2,000 requests/IP/300 sec | 2 WCU |
| 2 | `AWSCommonRules` | AWS-managed Core Rule Set; group result overridden to Count | 700 WCU |
| Default | Allow | Applies when no terminating rule blocks the request | — |

Approved IPs do not bypass the later rate limit or managed group. The actual IP set membership was not independently inspected; values are intentionally excluded. The managed rule group version was selected as Default (console displayed `Version_1.23_PLUS_RC_COUNT` at review). The edge template also specifies `SizeRestrictions_BODY` as an individual Count override. The regional group (`AWSCommonRulesCount`) has Count at group level and 700 WCU; it does not independently implement the viewer allowlist or rate limit. The template enables metrics on both WAFs, sampled requests on the edge, not regional sampled requests. The console showed logging & metrics as not enabled in the inventory; no dedicated WAF request-log destination or delivered WAF logs were verified. Group-level Count does not change individual terminating rule behavior inside the group and is not equivalent to evaluating every rule in Count. See [AWS WAF group overrides](https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-rule-group-override-options.html).

I verified CloudFront HTTPS-only access (HTTP rejected), VPC origin deployment and WAF rule configurations. The ALB origin-facing managed prefix list remained the configured SG source. The CloudFront service-managed SG was identified, but not applied. For production, consider the narrower service-managed SG and verify origin connectivity before changing it. See [CloudFront VPC origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html).

<table><tr><td align="center"><a href="../images/025-step-06-alb-inbound-rule.webp"><img src="../images/025-step-06-alb-inbound-rule.webp" alt="Screenshot 025: ALB HTTP port 80 restricted to CloudFront managed prefix list." width="960"></a></td></tr></table>

**Screenshot 025:** ALB HTTP port 80 restricted to CloudFront managed prefix list.

<br/>

---


<table><tr><td align="center"><a href="../images/026-step-06-app-inbound-rule.webp"><img src="../images/026-step-06-app-inbound-rule.webp" alt="Screenshot 026: EC2 TCP port 8000 restricted to ALB security group; no SSH rule." width="960"></a></td></tr></table>

**Screenshot 026:** EC2 TCP port 8000 restricted to ALB security group; no SSH rule.

<br/>

---


<table><tr><td align="center"><a href="../images/083-step-12-waf-viewer-rate-limiting-complete.png"><img src="../images/083-step-12-waf-viewer-rate-limiting-complete.png" alt="Screenshot 083: Rate-based blocking threshold: 2,000 requests per IP per five minutes." width="960"></a></td></tr></table>

**Screenshot 083:** Rate-based blocking threshold: 2,000 requests per IP per five minutes.

<br/>

---


<table><tr><td align="center"><a href="../images/087-step-12-regional-waf-managed-rule-group.png"><img src="../images/087-step-12-regional-waf-managed-rule-group.png" alt="Screenshot 087: Regional AWS-managed Core Rule Set and Count override." width="960"></a></td></tr></table>

**Screenshot 087:** Regional AWS-managed Core Rule Set and Count override.

<br/>

---

### VPN access-denial exercise

I attempted to access the CloudFront application through a VPN and received HTTP 403. This was consistent with the viewer IP restriction, but the response alone did not identify the terminating WAF rule. I did not independently verify the VPN source IP against the IP set, correlate the request with WAF telemetry or document a post-VPN access restoration.

<table><tr><td align="center"><a href="../images/097-waf-vpn-access-denied.png"><img src="../images/097-waf-vpn-access-denied.png" alt="Screenshot 097: VPN access attempt returned HTTP 403 from CloudFront." width="960"></a></td></tr></table>

**Screenshot 097:** CloudFront returned HTTP 403 during a VPN access attempt; exact blocking rule not independently confirmed.

<br/>

---

## Identity and access management

The instance profile trusts EC2 and uses `AmazonSSMManagedInstanceCore`. The template's inline policy grants DynamoDB GetItem, PutItem, UpdateItem and Query on the ticket table and relevant index; attachment-object PutObject, GetObject and DeleteObject under `attachments/*`; KMS permissions scoped to the application data key with `kms:ViaService` conditions for S3/DynamoDB; application log permissions; and CloudFormation SignalResource scoped to the stack. `logs:DescribeLogGroups` is wildcard scoped. This is a scoped application role, not an independently certified least-privilege audit. The OS uses IMDSv2 with token requirement and hop limit one. Root MFA was verified enabled and no active root access keys were observed. Additional IAM user/role review was not performed.

I connected to both private instances through Session Manager, checked the `aits` systemd service and local health, and verified the SSM and CloudWatch agents. No SSH ingress was needed. The application returned basic security headers including `X-Content-Type-Options`, `X-Frame-Options`, `Cache-Control: no-store` and `Referrer-Policy: no-referrer`. These are useful controls, not complete web application security.

<table><tr><td align="center"><a href="../images/066-step-10-session-manager-connection.png"><img src="../images/066-step-10-session-manager-connection.png" alt="Screenshot 066: Browser Session Manager shell connected to private EC2 in AZ A." width="960"></a></td></tr></table>

**Screenshot 066:** Browser Session Manager shell connected to private EC2 in AZ A.

<br/>

---


<table><tr><td align="center"><a href="../images/070-step-10-ssm-cloudwatch-agent-verification.png"><img src="../images/070-step-10-ssm-cloudwatch-agent-verification.png" alt="Screenshot 070: SSM and CloudWatch agents active; configured CloudWatch agent running." width="960"></a></td></tr></table>

**Screenshot 070:** SSM and CloudWatch agents active; configured CloudWatch agent running.

<br/>

---

## Encryption and data governance

Both S3 buckets have public access blocked and ownership enforced. Their policies deny insecure transport. The audit bucket policy permits CloudTrail to check ACL and write logs with source-trail and account path restrictions. The data KMS key encrypts DynamoDB and the attachments bucket; the audit key encrypts CloudTrail log files. Both keys are customer-managed and rotation enabled in the template. I verified an actual attachment object used SSE-KMS and observed trail encryption enabled with recent log delivery. I did not independently inspect audit object metadata or restore backups. EBS roots are encrypted and deleted on termination.

## Residual risk and future controls

| Limitation | Future production requirement |
| --- | --- |
| No application login, authorization, tenant isolation or CSRF protection | Identity integration, RBAC, session security and object-level access checks |
| Edge HTTPS only, private origin HTTP | End-to-end TLS where required |
| Viewer IPv4 allowlist only | Identity-based access, appropriate network and device controls |
| WAF group Count | Validate false positives and body-size handling before enabling blocking; test controlled rules |
| No file malware scan | Validate file types, scan uploads, quarantine suspicious objects |
| WAF log delivery and alert action delivery not tested | Configure and validate operational logging/notification end to end |
| Single Region; no restore test | Defined RTO/RPO, backup restore exercises and regional DR plan if required |
| Dependency ranges and latest AMI | Pin, scan, test and release immutable artifacts |

I made no additional security configuration changes after the working deployment. This document describes a training architecture and its limitations, not a production compliance claim.
