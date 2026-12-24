# Deployment guide

[← Project README](../README.md)

## Deployment basis

The included [CloudFormation template](../infrastructure/AITS-CloudOps-Enterprise-V3.1-VPCOrigin.yaml) is byte-for-byte identical to the supplied deployed template. The application source in `application/` is extracted for inspection; CloudFormation deploys the embedded copy. I deployed the stack `AwesomeITS` in `us-east-1` and observed 59 created resources and 18 outputs. The instructions below describe how to repeat the deployment; they are not a transcript of CLI commands I ran.

## Prerequisites

- An AWS training account with authorized CloudFormation, IAM, EC2/VPC, ELB, Auto Scaling, CloudFront, WAFv2, DynamoDB, S3, KMS, SNS, CloudWatch and CloudTrail permissions; review any service-linked role creation or organizational restrictions.
- Region `us-east-1` and two distinct supported AZs. AZ names can map to different physical locations in other accounts.
- Verify quotas for two NAT gateways/EIPs, the ALB, EC2 capacity, CloudFront VPC origins, global and regional WAF, and the origin-facing CloudFront managed IPv4 prefix list (`pl-3b927c52` in the deployed Region). Do not deploy the Region-specific template elsewhere unchanged.
- Determine authorized **public IPv4** CIDRs (ideally `/32` for a stable demonstration connection). Keep real CIDRs and email values out of a public repository. A changing ISP/VPN address may cause WAF to block the viewer.
- Review existing account-wide CloudTrail coverage to avoid duplicate management-event costs. Establish a budget and confirm expected charges before executing the change set. Use synthetic data only.

## Parameters

| Parameter | Demonstrated value / template behavior |
| --- | --- |
| `TeamCidr1` | Required authorized IPv4 CIDR, `/24` through `/32`; actual value omitted. |
| `TeamCidr2`–`TeamCidr5` | Optional additional IPv4 CIDRs; blank defaults; actual membership not independently inspected. |
| `AvailabilityZoneA`, `AvailabilityZoneB` | `us-east-1a`, `us-east-1b` |
| `InstanceType` | `t3.small` |
| `LatestAmiId` | `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64` |
| `EnableWaf` | `true` (additional regional WAF) |
| `EnableCloudTrail` | `true` |
| `AlertEmail` | Supplied and confirmed; private value omitted |
| `ManagedRulesMode` | `COUNT` (edge group override observed) |
| `ViewerRateLimit` | `2000` (per source IP, five-minute window) |
| `CloudFrontOriginSecurityGroupId` | Blank; managed prefix list ingress retained |

## Repeat using the console

1. In CloudFormation in N. Virginia, create a new stack using the supplied YAML template. Select a unique stack name (the historical deployment used `AwesomeITS`). Enter the authorized IPv4 CIDRs and configuration above. Set optional email only if you intend to receive alerts.
2. Review parameters and tags. The historical tags were `Project=AITS`, `Application=CloudOps Enterprise`, `Environment=Capstone` and `Name=AwesomeITS`. Review execution permissions and acknowledge IAM resource creation. The historical deployment did not select a dedicated CloudFormation service role; use an approved role if your environment requires it.
3. Create a standard change set and inspect resource additions and validation messages. With regional WAF, trail and email enabled, the template defines 59 resources. Counts can differ if conditional resources are disabled. The original deployment selected preservation of successful resources on provisioning failure, rather than automatic full rollback; choose failure handling consciously and account for costs of partial stacks.
4. Execute the reviewed change set. Observe events and stack resource status; CloudFront VPC origin and distribution provisioning may take time. If a bootstrap signal fails, inspect EC2 and application logs rather than manually bypassing creation checks. Wait for `CREATE_COMPLETE` before testing. Confirm the SNS email subscription if configured.
5. Read the stack outputs. Open `ApplicationUrl` over HTTPS from an approved IP. Confirm healthy targets and exercise the application with synthetic data. Do not expose the ALB or SSH merely to simplify troubleshooting.


<table><tr><td align="center"><a href="../images/007-step-05-stack-parameters.png"><img src="../images/007-step-05-stack-parameters.png" alt="Screenshot 007: Stack name and visible deployment parameters; origin security group parameter blank." width="960"></a></td></tr></table>

**Screenshot 007:** Stack name and visible deployment parameters; origin security group parameter blank.

<br/>

---


<table><tr><td align="center"><a href="../images/014-step-05-aws-managed-validation.webp"><img src="../images/014-step-05-aws-managed-validation.webp" alt="Screenshot 014: Supported AWS-managed deployment validations passed." width="960"></a></td></tr></table>

**Screenshot 014:** Supported AWS-managed deployment validations passed.

<br/>

---


<table><tr><td align="center"><a href="../images/055-step-09-cloudformation-outputs.webp"><img src="../images/055-step-09-cloudformation-outputs.webp" alt="Screenshot 055: Stack CREATE_COMPLETE, 18 outputs and application HTTPS endpoint." width="960"></a></td></tr></table>

**Screenshot 055:** Stack CREATE_COMPLETE, 18 outputs and application HTTPS endpoint.

<br/>

---

## Template organization


<p align="center"><img src="../architecture/cloudformation.svg" alt="Infrastructure as Code | deployment flow" width="1000"></p>

[Mermaid source](../architecture/cloudformation.mmd) · [SVG image](../architecture/cloudformation.svg) · [Rendered Mermaid view](../docs/DIAGRAMS.md#cloudformation)

The following inventory is derived directly from the unchanged YAML. A logical resource count is not a count of every service-created physical dependency: EC2 instances, ENIs, automatic target-tracking alarms and managed service resources may be created indirectly.

| Logical ID | AWS resource type | Condition / retention |
| --- | --- | --- |
| `Vpc` | `AWS::EC2::VPC` | Standard |
| `InternetGateway` | `AWS::EC2::InternetGateway` | Standard |
| `GatewayAttachment` | `AWS::EC2::VPCGatewayAttachment` | Standard |
| `PublicRouteTable` | `AWS::EC2::RouteTable` | Standard |
| `PublicDefaultRoute` | `AWS::EC2::Route` | Standard |
| `PublicSubnetA` | `AWS::EC2::Subnet` | Standard |
| `PrivateSubnetA` | `AWS::EC2::Subnet` | Standard |
| `PublicAssociationA` | `AWS::EC2::SubnetRouteTableAssociation` | Standard |
| `NatEipA` | `AWS::EC2::EIP` | Standard |
| `NatGatewayA` | `AWS::EC2::NatGateway` | Standard |
| `PrivateRouteTableA` | `AWS::EC2::RouteTable` | Standard |
| `PrivateDefaultRouteA` | `AWS::EC2::Route` | Standard |
| `PrivateAssociationA` | `AWS::EC2::SubnetRouteTableAssociation` | Standard |
| `PublicSubnetB` | `AWS::EC2::Subnet` | Standard |
| `PrivateSubnetB` | `AWS::EC2::Subnet` | Standard |
| `PublicAssociationB` | `AWS::EC2::SubnetRouteTableAssociation` | Standard |
| `NatEipB` | `AWS::EC2::EIP` | Standard |
| `NatGatewayB` | `AWS::EC2::NatGateway` | Standard |
| `PrivateRouteTableB` | `AWS::EC2::RouteTable` | Standard |
| `PrivateDefaultRouteB` | `AWS::EC2::Route` | Standard |
| `PrivateAssociationB` | `AWS::EC2::SubnetRouteTableAssociation` | Standard |
| `DynamoEndpoint` | `AWS::EC2::VPCEndpoint` | Standard |
| `S3Endpoint` | `AWS::EC2::VPCEndpoint` | Standard |
| `AlbSecurityGroup` | `AWS::EC2::SecurityGroup` | Standard |
| `AppSecurityGroup` | `AWS::EC2::SecurityGroup` | Standard |
| `DataKey` | `AWS::KMS::Key` | Retain |
| `TicketsTable` | `AWS::DynamoDB::Table` | Retain |
| `AttachmentsBucket` | `AWS::S3::Bucket` | Retain |
| `AttachmentsPolicy` | `AWS::S3::BucketPolicy` | Standard |
| `AppLogGroup` | `AWS::Logs::LogGroup` | Standard |
| `FlowLogGroup` | `AWS::Logs::LogGroup` | Standard |
| `FlowLogRole` | `AWS::IAM::Role` | Standard |
| `VpcFlowLog` | `AWS::EC2::FlowLog` | Standard |
| `AppRole` | `AWS::IAM::Role` | Standard |
| `AppInstanceProfile` | `AWS::IAM::InstanceProfile` | Standard |
| `LoadBalancer` | `AWS::ElasticLoadBalancingV2::LoadBalancer` | Standard |
| `TargetGroup` | `AWS::ElasticLoadBalancingV2::TargetGroup` | Standard |
| `HttpListener` | `AWS::ElasticLoadBalancingV2::Listener` | Standard |
| `AppLaunchTemplate` | `AWS::EC2::LaunchTemplate` | Standard |
| `AppAutoScalingGroup` | `AWS::AutoScaling::AutoScalingGroup` | Standard |
| `CpuScalingPolicy` | `AWS::AutoScaling::ScalingPolicy` | Standard |
| `AlarmTopic` | `AWS::SNS::Topic` | Standard |
| `EmailSubscription` | `AWS::SNS::Subscription` | HasEmail |
| `UnhealthyTargetAlarm` | `AWS::CloudWatch::Alarm` | Standard |
| `Alb5xxAlarm` | `AWS::CloudWatch::Alarm` | Standard |
| `DynamoThrottleAlarm` | `AWS::CloudWatch::Alarm` | Standard |
| `WebAcl` | `AWS::WAFv2::WebACL` | UseWaf |
| `WebAclAssociation` | `AWS::WAFv2::WebACLAssociation` | UseWaf |
| `AuditBucket` | `AWS::S3::Bucket` | UseTrail · Retain |
| `AuditBucketPolicy` | `AWS::S3::BucketPolicy` | UseTrail |
| `Trail` | `AWS::CloudTrail::Trail` | UseTrail |
| `AlbIngressFromCloudFront` | `AWS::EC2::SecurityGroupIngress` | Standard |
| `CloudFrontVpcOrigin` | `AWS::CloudFront::VpcOrigin` | Standard |
| `ViewerIpSet` | `AWS::WAFv2::IPSet` | Standard |
| `EdgeWebAcl` | `AWS::WAFv2::WebACL` | Standard |
| `CloudFrontDistribution` | `AWS::CloudFront::Distribution` | Standard |
| `AuditKey` | `AWS::KMS::Key` | UseTrail · Retain |
| `HealthyTargetAlarm` | `AWS::CloudWatch::Alarm` | Standard |
| `OperationsDashboard` | `AWS::CloudWatch::Dashboard` | Standard |

## Outputs

| Output | Use |
| --- | --- |
| `ApplicationUrl` | HTTPS application URL; use approved viewer IPv4 CIDR. Synthetic data only. |
| `AlbDnsName` | Internal ALB DNS name; private IPs with CloudFront-restricted ingress. |
| `VpcId` | AITS VPC ID. |
| `AutoScalingGroup` | EC2 Auto Scaling group. |
| `TargetGroupArn` | ALB target group ARN. |
| `TicketTableName` | Retained DynamoDB table with PITR. |
| `AttachmentBucketName` | Retained private S3 bucket; versioned and SSE-KMS encrypted. |
| `DataKeyArn` | Retained KMS key; do not delete until retained data is no longer needed. |
| `ApplicationLogGroup` | CloudWatch app and bootstrap log group. |
| `VpcFlowLogGroup` | CloudWatch VPC flow log group. |
| `AlertTopicArn` | SNS monitoring topic. |
| `AuditBucketName` | Retained optional CloudTrail S3 bucket. |
| `CloudFrontVpcOriginId` | CloudFront VPC origin ID for deployment verification. |
| `AlbSecurityGroupId` | Internal ALB security group for post-deployment ingress verification. |
| `CloudFrontDistributionId` | CloudFront distribution ID. |
| `CloudFrontDomainName` | AWS-assigned viewer hostname. |
| `OperationsDashboardName` | CloudWatch operations dashboard. |
| `AuditKeyArn` | Retained CloudTrail KMS key; keep until audit data is no longer needed. |

## Verification and troubleshooting reference

The following commands are **reproducible examples** except where explicitly identified as observed. Use your own stack name, Region and authorized AWS identity. Never paste credentials into a public issue or README.

```bash
aws cloudformation describe-stacks --stack-name AwesomeITS --region us-east-1 \
  --query 'Stacks[0].{Status:StackStatus,Outputs:Outputs}'
aws cloudformation list-stack-resources --stack-name AwesomeITS --region us-east-1
```

On a connected private instance (the following local checks were observed during the exercise):

```bash
whoami
hostname
cat /etc/os-release
uptime
systemctl is-active aits
systemctl is-enabled aits
systemctl status aits --no-pager
curl -i --max-time 10 http://127.0.0.1:8000/health
```

For a new deployment, use these additional diagnostic examples if needed:

```bash
sudo tail -n 100 /var/log/aits-bootstrap.log
sudo tail -n 100 /var/log/aits/app.log
sudo systemctl status amazon-ssm-agent amazon-cloudwatch-agent --no-pager
```

- If the viewer gets 403, check the current public IPv4 CIDR and HTTPS scheme; do not remove the WAF restriction. A 403 can have multiple causes.
- If no target is healthy, inspect bootstrap, systemd, port 8000, the target group's health path and ALB-to-EC2 SG reference. Inspect NAT/routes/endpoints and IAM for package or API failures.
- If a change set fails, review CloudFormation events and dependencies; do not assume all partially created resources are gone. Review the [cleanup runbook](CLEANUP.md).

Additional deployment evidence: [008 — Stack tags and no dedicated CloudFormation service role selected](../images/008-step-05-stack-tags.webp) · [018 — Resource inventory including CloudFront VPC Origin, KMS, WAF and alarms](../images/018-step-05-resources-complete-02.webp) · [019 — Resource inventory including ALB, NAT gateways, dashboard and routing](../images/019-step-05-resources-complete-03.webp) · [020 — Resource inventory including subnets, endpoints, DynamoDB, trail and WAF](../images/020-step-05-resources-complete-04.webp) · [021 — Final resource inventory rows, including VPC Flow Logs and regional WAF association](../images/021-step-05-resources-complete-05.webp)
