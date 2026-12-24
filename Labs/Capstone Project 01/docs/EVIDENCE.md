# Implementation evidence index

[← Project README](../README.md)

This index contains 80 selected technical evidence images. Original capture numbers are preserved so cross-references remain stable. Numbering gaps reflect omitted duplicate, nontechnical or privacy-sensitive captures. Full-resolution image links are included throughout the project; selected screenshots appear inline with spacing and readable captions. Publication copies retain supplied redactions and additional privacy masks where required. No screenshots were fabricated. Some nonsecret resource identifiers remain visible for technical traceability. Review images before public publication.

| Capture | Evidence | Placement |
| --- | --- | --- |
| 003 | [Regional managed prefix list inventory, including CloudFront origin-facing IPv4.](../images/003-step-03-managed-prefix-lists.webp) | Supporting evidence |
| 004 | [CloudShell Availability Zone name and physical ID mapping.](../images/004-step-03-availability-zones.webp) | Supporting evidence |
| 007 | [Stack name and visible deployment parameters; origin security group parameter blank.](../images/007-step-05-stack-parameters.png) | Supporting evidence |
| 008 | [Stack tags and no dedicated CloudFormation service role selected.](../images/008-step-05-stack-tags.webp) | Supporting evidence |
| 012 | [Standard change set ready for execution with 59 resource additions.](../images/012-step-05-change-set-ready.webp) | README |
| 014 | [Supported AWS-managed deployment validations passed.](../images/014-step-05-aws-managed-validation.webp) | Supporting evidence |
| 017 | [Stack CREATE_COMPLETE and resource inventory (part 1).](../images/017-step-05-resources-complete-01.webp) | README |
| 018 | [Resource inventory including CloudFront VPC Origin, KMS, WAF and alarms.](../images/018-step-05-resources-complete-02.webp) | Supporting evidence |
| 019 | [Resource inventory including ALB, NAT gateways, dashboard and routing.](../images/019-step-05-resources-complete-03.webp) | Supporting evidence |
| 020 | [Resource inventory including subnets, endpoints, DynamoDB, trail and WAF.](../images/020-step-05-resources-complete-04.webp) | Supporting evidence |
| 021 | [Final resource inventory rows, including VPC Flow Logs and regional WAF association.](../images/021-step-05-resources-complete-05.webp) | Supporting evidence |
| 022 | [VPC details, DNS enabled and four-subnet resource map.](../images/022-step-06-vpc-details-resource-map.png) | Supporting evidence |
| 023 | [CIDRs, subnet associations, route counts, NAT and gateway endpoint connections.](../images/023-step-06-expanded-resource-map.webp) | README |
| 025 | [ALB HTTP port 80 restricted to CloudFront managed prefix list.](../images/025-step-06-alb-inbound-rule.webp) | Supporting evidence |
| 026 | [EC2 TCP port 8000 restricted to ALB security group; no SSH rule.](../images/026-step-06-app-inbound-rule.webp) | Supporting evidence |
| 027 | [Two running t3.small instances in separate AZs, 3/3 status checks, no public IPv4.](../images/027-step-07-ec2-instances.webp) | Supporting evidence |
| 028 | [Auto Scaling at desired capacity 2; minimum 2, maximum 6; launch template v1.](../images/028-step-07-asg-capacity-launch-template.webp) | README |
| 029 | [Private subnets, balanced AZ distribution and EC2/ELB health checks with 900-second grace period.](../images/029-step-07-asg-network-health.webp) | Supporting evidence |
| 030 | [Default cooldown 300 seconds, warmup 180 seconds, service-linked role.](../images/030-step-07-asg-advanced.webp) | Supporting evidence |
| 031 | [Enabled target tracking at 50% average CPU, warmup 180 seconds and scale-in enabled.](../images/031-step-07-cpu-target-tracking.webp) | Supporting evidence |
| 032 | [Active internal IPv4 Application Load Balancer in two private subnets.](../images/032-step-07-internal-alb.webp) | Supporting evidence |
| 033 | [HTTP:80 listener forwarding 100% to target group; stickiness off.](../images/033-step-07-alb-listener.webp) | Supporting evidence |
| 034 | [HTTP:8000 target group with /health, success code 200 and two healthy targets.](../images/034-step-07-target-group-health.webp) | README |
| 035 | [Active on-demand table with TicketID string partition key and PITR on.](../images/035-step-08-dynamodb-settings.webp) | Supporting evidence |
| 036 | [Warm throughput, deletion protection off, TTL off and customer-managed KMS key.](../images/036-step-08-dynamodb-encryption-throughput.webp) | Supporting evidence |
| 038 | [Active StatusCreatedIndex, TicketStatus partition key, CreatedAt sort key, ALL projection.](../images/038-step-08-dynamodb-gsi.webp) | README |
| 040 | [Attachment bucket versioning enabled.](../images/040-step-08-attachments-versioning.webp) | Supporting evidence |
| 041 | [Attachment bucket SSE-KMS, Bucket Key enabled and project tags.](../images/041-step-08-attachments-encryption-tags.webp) | Supporting evidence |
| 042 | [Attachment bucket Block all public access on.](../images/042-step-08-attachments-block-public-access.webp) | Supporting evidence |
| 043 | [DenyInsecureTransport policy for the bucket and objects.](../images/043-step-08-attachments-bucket-policy.webp) | Supporting evidence |
| 045 | [bucket owner enforced, no public ACL grants.](../images/045-step-08-attachments-acl-redacted.webp) | Supporting evidence |
| 046 | [Two enabled lifecycle rules for noncurrent versions and incomplete multipart uploads.](../images/046-step-08-attachments-lifecycle.webp) | Supporting evidence |
| 047 | [Audit bucket versioning enabled.](../images/047-step-08-audit-versioning.webp) | Supporting evidence |
| 048 | [Audit bucket SSE-S3 default encryption, Bucket Key disabled and project tags.](../images/048-step-08-audit-encryption-tags.webp) | Supporting evidence |
| 049 | [Audit bucket Block all public access on.](../images/049-step-08-audit-block-public-access.webp) | Supporting evidence |
| 050 | [CloudTrail service permissions scoped to source trail and account log path.](../images/050-step-08-audit-policy-cloudtrail.webp) | Supporting evidence |
| 051 | [Bucket owner full control condition and denial of insecure transport.](../images/051-step-08-audit-policy-secure-transport.webp) | Supporting evidence |
| 053 | [No lifecycle or replication rules configured.](../images/053-step-08-audit-lifecycle-replication.webp) | Supporting evidence |
| 054 | [CloudFront-hosted application loaded with serving instance in AZ B.](../images/054-step-09-live-application.webp) | Supporting evidence |
| 055 | [Stack CREATE_COMPLETE, 18 outputs and application HTTPS endpoint.](../images/055-step-09-cloudformation-outputs.webp) | Supporting evidence |
| 056 | [First synthetic support ticket shown under Open.](../images/056-step-09-first-ticket.png) | Supporting evidence |
| 057 | [First ticket persisted in DynamoDB; scan returned one item.](../images/057-step-09-first-ticket-dynamodb.webp) | Supporting evidence |
| 058 | [Second synthetic ticket form with a file selected and serving instance in AZ A.](../images/058-step-09-attachment-form.webp) | Supporting evidence |
| 059 | [Two Open tickets; second ticket has a Download link.](../images/059-step-09-second-ticket.webp) | README |
| 060 | [Two persisted tickets; AttachmentKey and AttachmentName present for VPN ticket.](../images/060-step-09-attachment-metadata-dynamodb.webp) | Supporting evidence |
| 061 | [443-byte attachment stored under ticket-specific S3 key.](../images/061-step-09-s3-uploaded-object.webp) | Supporting evidence |
| 062 | [Actual uploaded object uses SSE-KMS, Bucket Key enabled, S3 Standard and CRC32.](../images/062-step-09-s3-object-encryption.webp) | README |
| 063 | [Application download opened in text editor; visible synthetic diagnostic contents match.](../images/063-step-09-attachment-download.webp) | Supporting evidence |
| 064 | [VPN ticket retrieved under In progress filter; attachment link preserved.](../images/064-step-09-ticket-status-filter.png) | Supporting evidence |
| 065 | [Updated ticket status persisted; first ticket remained Open.](../images/065-step-09-ticket-status-dynamodb.webp) | README |
| 066 | [Browser Session Manager shell connected to private EC2 in AZ A.](../images/066-step-10-session-manager-connection.png) | Supporting evidence |
| 067 | [ssm-user, private hostname, Amazon Linux 2023 and uptime.](../images/067-step-10-ec2-os-verification.png) | Supporting evidence |
| 068 | [aits.service active and enabled; Gunicorn master and two workers on port 8000.](../images/068-step-10-application-systemd-service.png) | Supporting evidence |
| 069 | [Local /health returned HTTP 200, JSON status ok and security headers.](../images/069-step-10-local-health-endpoint.png) | README |
| 070 | [SSM and CloudWatch agents active; configured CloudWatch agent running.](../images/070-step-10-ssm-cloudwatch-agent-verification.png) | Supporting evidence |
| 071 | [Second private EC2 instance accessible through Session Manager; application service verified.](../images/071-step-10-second-ec2-instance-verification.png) | Supporting evidence |
| 073 | [HTTPS health endpoint returns HTTP 200 via CloudFront.](../images/073-step-11-external-https-health-verification.png) | Supporting evidence |
| 074 | [HTTP request rejected with 403 under HTTPS-only viewer policy.](../images/074-step-11-http-access-rejected.png) | Supporting evidence |
| 075 | [CloudFront HTTPS-only viewer protocol policy.](../images/075-step-11-cloudfront-viewer-protocol-policy.png) | Supporting evidence |
| 076b | [CloudFront VPC origin configuration and private HTTP origin settings.](../images/076b-step-12-cloudfront-origin-configuration-full-view.png) | Supporting evidence |
| 077 | [CloudFront VPC origin deployed and linked to internal ALB.](../images/077-step-12-vpc-origin-resource-details.png) | README |
| 078 | [Global WAF enabled on CloudFront distribution.](../images/078-step-12-cloudfront-waf-association.png) | Supporting evidence |
| 078b | [WAF request summary: 28 total, 27 allowed and one blocked; blocking rule not established.](../images/078b-step-12-waf-request-metrics.png) | Supporting evidence |
| 081 | [Global WAF rule order, actions and capacity.](../images/081-step-12-cloudfront-waf-rule-configuration.png) | README |
| 082 | [Block rule uses NOT viewer IP set; source IP inspection.](../images/082-step-12-waf-viewer-ip-restriction-rule.png) | Supporting evidence |
| 083 | [Rate-based blocking threshold: 2,000 requests per IP per five minutes.](../images/083-step-12-waf-viewer-rate-limiting-complete.png) | Supporting evidence |
| 084 | [Global AWS-managed Core Rule Set, 700 WCU, Count override.](../images/084-step-12-aws-managed-common-rules.png) | Supporting evidence |
| 085 | [Global Web ACL default Allow and 703 WCU total capacity.](../images/085-step-12-global-waf-default-action.png) | Supporting evidence |
| 086 | [Regional WAF rule inventory; one Count rule, 700 WCU.](../images/086-step-12-regional-alb-waf-rules.png) | Supporting evidence |
| 087 | [Regional AWS-managed Core Rule Set and Count override.](../images/087-step-12-regional-waf-managed-rule-group.png) | Supporting evidence |
| 089 | [One EC2 instance selected for termination; irreversible action confirmation.](../images/089-step-13-instance-termination-confirmation.png) | Supporting evidence |
| 090 | [Original AZ A instance terminated while AZ B instance remains running.](../images/090-step-13-instance-terminated.png) | README |
| 091 | [New service request persisted and displayed after termination; served by surviving instance.](../images/091-step-13-application-available-after-instance-termination.png) | README |
| 092 | [Auto Scaling launched a replacement instance in AZ A; status initializing.](../images/092-step-13-automatic-instance-replacement.png) | README |
| 093 | [CloudWatch target health metrics show a dip and recovery after controlled termination.](../images/093-step-14-cloudwatch-target-health-metrics.png) | README |
| 094 | [Six alarm states and thresholds; scale-in alarm active and four action warnings visible.](../images/094-step-14-cloudwatch-alarms.png) | README |
| 095 | [Multi-region CloudTrail logging, recent delivery, validation and SSE-KMS enabled.](../images/095-step-14-cloudtrail-audit-logging.png) | README |
| 096c | [SNS email subscription confirmation succeeded.](../images/096c-step-14-sns-subscription-confirmed.png) | Supporting evidence |
| 096d | [SNS console confirms the email subscription.](../images/096d-step-14-sns-console-confirmed-subscription.png) | README |
| 097 | [CloudFront returned HTTP 403 during a VPN access attempt; exact blocking rule not independently confirmed.](../images/097-waf-vpn-access-denied.png) | Supporting evidence |
