# Cost optimization and operational economics

[← Project README](../README.md)

I configured a $100 AWS budget for project cost awareness. I did not derive a final actual project cost from billing data. The budget should not be interpreted as a spending cap or as an estimate of the architecture's monthly cost. No personal billing or promotional-credit information is included.

| Cost driver | Why it exists | Design consideration |
| --- | --- | --- |
| Two EC2 `t3.small` and 10 GiB gp3 roots | Minimum resilient compute footprint | Two instances continuously run; right-size only after workload measurements. Burstable CPU credits may affect sustained usage and cost. |
| Two NAT gateways and EIPs | Independent AZ egress | Hourly, public IPv4 and data-processing charges; one NAT would reduce fixed cost but introduces cross-AZ dependency/possible transfer cost. |
| Internal ALB | Health-aware routing | Hourly and usage-based capacity units. |
| CloudFront and VPC origin | Controlled HTTPS edge | Request/data transfer and applicable origin/network costs; caching disabled because ticket content is dynamic. |
| Two WAF ACLs | Layered inspection | ACL, rule and request charges; 703 and 700 WCU separately below the additional capacity threshold displayed in the console. |
| DynamoDB on-demand and PITR | Managed persistence | Pay for requests, storage, index usage and recovery features. |
| S3 + KMS | Attachment and audit storage | Object versions, requests, encryption API/key costs; attachment lifecycle and Bucket Keys reduce avoidable usage. |
| CloudWatch | Metrics, alarms, logs and dashboard | Detailed EC2 metrics, ingestion, storage, queries, alarms and dashboards have applicable pricing. Both log groups retain 14 days. |
| CloudTrail | Management-event auditing | Review existing trails and duplicate coverage; log storage and encryption cost still apply. |

I used the gateway endpoints to route eligible S3/DynamoDB traffic without NAT. The ASG bounds automatic instance count at six and maintains a minimum of two. A low-CPU alarm can remain active at the minimum. It is not necessary to reduce minimum capacity for a resilient demo just because CPU is low.

For a future deployment, estimate usage using the [AWS Pricing Calculator](https://calculator.aws/) and review the [AWS Budgets console](https://console.aws.amazon.com/billing/home#/budgets). Prices vary by Region and usage, so no unsupported monthly figure is published. After the presentation, use the approved [cleanup procedure](CLEANUP.md) or explicitly account for continued charges. Retained data and KMS keys can continue generating charges after stack deletion.
