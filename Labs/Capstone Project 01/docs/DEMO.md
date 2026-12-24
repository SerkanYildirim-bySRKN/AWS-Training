# Capstone presentation and demonstration notes

[← Project README](../README.md)

## Suggested presentation sequence

| Section | Main point | Evidence |
| --- | --- | --- |
| Problem | Centralized service requests and incident management | Application screenshot 059 |
| Architecture | Controlled HTTPS entry, private compute, Multi-AZ and managed data | Solution architecture SVG |
| Automation | One YAML template created 59 resources; 18 outputs | Change set 012 and stack 017 |
| Security | IPv4 restriction, private ALB/EC2, role-based access, KMS | 077, 081, 062 |
| Application | Create, attach, download and update synthetic ticket | 059, 063, 065 |
| Resilience | One instance terminated, new ticket created, new EC2 launched | 090, 091, 092, 093 |
| Operations | Metrics, CloudTrail delivery, confirmed SNS | 094, 095, 096d |
| Conclusion | IaC, stateless compute and recovery; production enhancements | Results section |

## Demo narrative

I designed CloudOps Enterprise to separate the application layer from persistent data. Rather than manually provisioning dozens of services, I described the architecture in CloudFormation and deployed it through a reviewed change set. CloudFront exposes an HTTPS endpoint with viewer IP and rate controls. The ALB and EC2 instances remain private across two Availability Zones. Each instance uses an IAM role to reach DynamoDB and S3.

The strongest demonstration was a controlled instance failure: I terminated the AZ A instance. A new support ticket was successfully created through the AZ B instance. Auto Scaling then launched a replacement in AZ A, and CloudWatch metrics showed target health recovery. This validates self-healing and observed application continuity, but not continuous zero downtime or demand-based scaling.

## Live demonstration (non-destructive)

Use the existing HTTPS endpoint from an authorized network. Show a synthetic ticket, change status or create a new synthetic request if desired. Show the recorded resilience screenshots instead of repeating a termination before the presentation. If available, show CloudWatch metrics and the confirmed SNS subscription without exposing email or account IDs. If live access fails, use the existing screenshots and explain the actual result rather than changing security controls.

## Questions to be prepared for

| Question | Answer |
| --- | --- |
| Why CloudFormation? | Declarative provisioning, dependencies, repeatability and reusable outputs. |
| Why private ALB and EC2? | Reduce direct exposure while allowing a controlled CloudFront VPC origin entry. |
| Why DynamoDB instead of RDS? | Simple access patterns and managed key-based storage; no relational joins required for the demo. |
| What if both EC2 instances are lost? | ASG attempts two replacements, but service can be unavailable until one target is healthy; managed data resources remain. This was not tested. |
| Why is a CPU alarm red? | Low utilization breaches the scale-in threshold; minimum capacity remains two. This is not a security incident. |
| Is this production ready? | No. Authentication, authorization, end-to-end TLS, tested alerts, full security testing, restore and load tests are required. |
| What about costs? | Two NATs and two EC2s are deliberate availability trade-offs; cost management uses a budget and bounded capacity. Cleanup was not performed. |
