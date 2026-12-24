# Validation and resilience test report

[← Project README](../README.md)

## Scope and test results

I validated actual service behavior from the deployed environment using synthetic tickets. The table distinguishes configuration evidence, observed behavior and checks not performed. This is an engineering demonstration, not a formal load, penetration or disaster recovery test.

| Test / check | Result | Evidence |
| --- | --- | --- |
| Stack creation | Verified, `CREATE_COMPLETE`; 59 resources, 18 outputs | [017 — Stack CREATE_COMPLETE and resource inventory (part 1)](../images/017-step-05-resources-complete-01.webp) · [055 — Stack CREATE_COMPLETE, 18 outputs and application HTTPS endpoint](../images/055-step-09-cloudformation-outputs.webp) |
| Initial private EC2 and target health | Verified two running instances and two healthy ALB targets | [027 — Two running t3.small instances in separate AZs, 3/3 status checks, no public IPv4](../images/027-step-07-ec2-instances.webp) · [034 — HTTP:8000 target group with /health, success code 200 and two healthy targets](../images/034-step-07-target-group-health.webp) |
| Ticket create and query | Passed; ticket persisted and displayed | [056 — First synthetic support ticket shown under Open](../images/056-step-09-first-ticket.png) · [057 — First ticket persisted in DynamoDB; scan returned one item](../images/057-step-09-first-ticket-dynamodb.webp) |
| Attachment upload and metadata | Passed; 443-byte object and reference recorded | [058 — Second synthetic ticket form with a file selected and serving instance in AZ A](../images/058-step-09-attachment-form.webp) · [060 — Two persisted tickets; AttachmentKey and AttachmentName present for VPN ticket](../images/060-step-09-attachment-metadata-dynamodb.webp) · [061 — 443-byte attachment stored under ticket-specific S3 key](../images/061-step-09-s3-uploaded-object.webp) |
| Object encryption | Verified SSE-KMS on uploaded object | [062 — Actual uploaded object uses SSE-KMS, Bucket Key enabled, S3 Standard and CRC32](../images/062-step-09-s3-object-encryption.webp) |
| Download | Passed; synthetic file contents inspected | [063 — Application download opened in text editor; visible synthetic diagnostic contents match](../images/063-step-09-attachment-download.webp) |
| Status update | Passed; In progress filter and database record | [064 — VPN ticket retrieved under In progress filter; attachment link preserved](../images/064-step-09-ticket-status-filter.png) · [065 — Updated ticket status persisted; first ticket remained Open](../images/065-step-09-ticket-status-dynamodb.webp) |
| Private management | Passed; both instances accessed via SSM | [066 — Browser Session Manager shell connected to private EC2 in AZ A](../images/066-step-10-session-manager-connection.png) · [071 — Second private EC2 instance accessible through Session Manager; application service verified](../images/071-step-10-second-ec2-instance-verification.png) |
| HTTPS / HTTP policy | Passed; HTTPS 200, HTTP 403 | [073 — HTTPS health endpoint returns HTTP 200 via CloudFront](../images/073-step-11-external-https-health-verification.png) · [074 — HTTP request rejected with 403 under HTTPS-only viewer policy](../images/074-step-11-http-access-rejected.png) · [075 — CloudFront HTTPS-only viewer protocol policy](../images/075-step-11-cloudfront-viewer-protocol-policy.png) |
| Global WAF | Configured; one blocked request observed, rule unknown | [078b — WAF request summary: 28 total, 27 allowed and one blocked; blocking rule not established](../images/078b-step-12-waf-request-metrics.png) · [081 — Global WAF rule order, actions and capacity](../images/081-step-12-cloudfront-waf-rule-configuration.png) · [082 — Block rule uses NOT viewer IP set; source IP inspection](../images/082-step-12-waf-viewer-ip-restriction-rule.png) · [083 — Rate-based blocking threshold: 2,000 requests per IP per five minutes](../images/083-step-12-waf-viewer-rate-limiting-complete.png) · [084 — Global AWS-managed Core Rule Set, 700 WCU, Count override](../images/084-step-12-aws-managed-common-rules.png) · [085 — Global Web ACL default Allow and 703 WCU total capacity](../images/085-step-12-global-waf-default-action.png) |
| Regional WAF | Configured Count rule; default Allow user confirmed | [086 — Regional WAF rule inventory; one Count rule, 700 WCU](../images/086-step-12-regional-alb-waf-rules.png) · [087 — Regional AWS-managed Core Rule Set and Count override](../images/087-step-12-regional-waf-managed-rule-group.png) · [021 — Final resource inventory rows, including VPC Flow Logs and regional WAF association](../images/021-step-05-resources-complete-05.webp) |
| Single instance loss | Passed; new ticket through surviving instance, automatic replacement | [090 — Original AZ A instance terminated while AZ B instance remains running](../images/090-step-13-instance-terminated.png) · [091 — New service request persisted and displayed after termination; served by surviving instance](../images/091-step-13-application-available-after-instance-termination.png) · [092 — Auto Scaling launched a replacement instance in AZ A; status initializing](../images/092-step-13-automatic-instance-replacement.png) · [093 — CloudWatch target health metrics show a dip and recovery after controlled termination](../images/093-step-14-cloudwatch-target-health-metrics.png) |
| CPU scaling | Policy verified; no load-driven capacity change tested | [031 — Enabled target tracking at 50% average CPU, warmup 180 seconds and scale-in enabled](../images/031-step-07-cpu-target-tracking.webp) · [094 — Six alarm states and thresholds; scale-in alarm active and four action warnings visible](../images/094-step-14-cloudwatch-alarms.png) |
| CloudWatch metrics | Verified target-health change and alarms | [093 — CloudWatch target health metrics show a dip and recovery after controlled termination](../images/093-step-14-cloudwatch-target-health-metrics.png) · [094 — Six alarm states and thresholds; scale-in alarm active and four action warnings visible](../images/094-step-14-cloudwatch-alarms.png) |
| Log streams / VPC Flow Logs | Configured; actual record delivery not inspected | [070 — SSM and CloudWatch agents active; configured CloudWatch agent running](../images/070-step-10-ssm-cloudwatch-agent-verification.png) · [021 — Final resource inventory rows, including VPC Flow Logs and regional WAF association](../images/021-step-05-resources-complete-05.webp) |
| CloudTrail | Active trail and latest log/validation delivery verified; individual object metadata not inspected | [095 — Multi-region CloudTrail logging, recent delivery, validation and SSE-KMS enabled](../images/095-step-14-cloudtrail-audit-logging.png) |
| SNS | Subscription confirmed; actual alarm email delivery not tested | [096c — SNS email subscription confirmation succeeded](../images/096c-step-14-sns-subscription-confirmed.png) · [096d — SNS console confirms the email subscription](../images/096d-step-14-sns-console-confirmed-subscription.png) |
| Full AZ loss / both instances terminated | Not performed; theoretical scenario only | — |
| VPN access attempt | HTTP 403 observed; consistent with IP restriction; exact rule and post-VPN access restoration not verified | [097 — VPN access denied](../images/097-waf-vpn-access-denied.png) |
| Database restore / load and comprehensive security testing | Not performed | — |

## Functional application exercise

I first created an Open synthetic support ticket. I then created a second VPN-related ticket with a diagnostic text file, verified the persisted data and downloaded the file from the application's Download link. I changed the second ticket to In progress and verified the result in the filtered UI and DynamoDB. Because the status index is eventually consistent, a transient delay in filter results would not necessarily indicate a failed write.

<table><tr><td align="center"><a href="../images/057-step-09-first-ticket-dynamodb.webp"><img src="../images/057-step-09-first-ticket-dynamodb.webp" alt="Screenshot 057: First ticket persisted in DynamoDB; scan returned one item." width="960"></a></td></tr></table>

**Screenshot 057:** First ticket persisted in DynamoDB; scan returned one item.

<br/>

---


<table><tr><td align="center"><a href="../images/061-step-09-s3-uploaded-object.webp"><img src="../images/061-step-09-s3-uploaded-object.webp" alt="Screenshot 061: 443-byte attachment stored under ticket-specific S3 key." width="960"></a></td></tr></table>

**Screenshot 061:** 443-byte attachment stored under ticket-specific S3 key.

<br/>

---


<table><tr><td align="center"><a href="../images/063-step-09-attachment-download.webp"><img src="../images/063-step-09-attachment-download.webp" alt="Screenshot 063: Application download opened in text editor; visible synthetic diagnostic contents match." width="960"></a></td></tr></table>

**Screenshot 063:** Application download opened in text editor; visible synthetic diagnostic contents match.

<br/>

---


<table><tr><td align="center"><a href="../images/064-step-09-ticket-status-filter.png"><img src="../images/064-step-09-ticket-status-filter.png" alt="Screenshot 064: VPN ticket retrieved under In progress filter; attachment link preserved." width="960"></a></td></tr></table>

**Screenshot 064:** VPN ticket retrieved under In progress filter; attachment link preserved.

<br/>

---

## Controlled resilience exercise


<p align="center"><img src="../architecture/self-healing.svg" alt="Resilience | controlled instance termination" width="1000"></p>

[Mermaid source](../architecture/self-healing.mmd) · [SVG image](../architecture/self-healing.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#self-healing)

| Event (Dec 15, 2026; UTC) | Observed result |
| --- | --- |
| Termination capture | Original AZ A instance was shown as Terminated. AZ B instance remained Running with 3/3 EC2 checks passed. |
| 19:06:34 | New ticket `AITS-D1FA3CF1FAE9` was timestamped in the application. The serving instance was the surviving AZ B instance. |
| Subsequent instance capture | New EC2 `i-0b4bc7741320d8937` was Running in AZ A with checks initializing. |
| CloudWatch review | HealthyHostCount recovered to two; UnHealthyHostCount returned to zero. Health alarms were OK. |

The ticket time is taken from the visible UTC timestamp; other events are ordered by capture sequence; they are not a measured RTO or continuous availability record. The replacement was launched without a manual EC2 launch action. The final metric recovery supports restoration of the target count but is not an individual replacement instance status-check screenshot.

### What the test established

- The remaining target served a successful request and wrote a new ticket after the first instance was terminated.
- Auto Scaling restored running capacity by launching a new instance in the same AZ as the lost instance; this illustrates AZ balancing, not a guaranteed replacement AZ in every failure.
- Data was external to the removed compute instance, so the compute failure did not remove the DynamoDB table or S3 buckets. The new post-failure ticket was observed in the list. I did not retest every historical attachment after termination.

### Theoretical simultaneous failure (not tested)

If both instances were manually terminated while desired capacity remained two, the ASG would normally attempt to launch two new instances. Until at least one healthy target was available the application could return errors, even though CloudFront, WAF, ALB, DynamoDB and S3 still existed. Launches can fail or be delayed due to quotas, capacity, IAM or bootstrap dependencies. No guarantee of zero downtime follows from self-healing.

Reference: [EC2 Auto Scaling health checks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html).

### Reproduction considerations

For an approved isolated training deployment only, verify both ALB targets are healthy, ensure no local-only data is required and confirm desired capacity remains two. Terminate **one** instance, check application access and a synthetic write, observe the replacement in EC2 and the recovered ALB target health. Never terminate both to prove a theoretical scenario. Termination is irreversible and can temporarily interrupt service. Do not manually launch a replacement or change ASG desired capacity during this test.
