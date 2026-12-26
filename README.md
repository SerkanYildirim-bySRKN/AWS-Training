<p align="center">
  <a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/assets/aws-training-banner.svg"><img src="assets/aws-training-banner.svg" alt="AWS Training — Cloud Engineering Portfolio" width="100%"></a>
</p>

# AWS Training | Cloud Engineering Portfolio

A collection of **hands-on Amazon Web Services Activities** documenting infrastructure configuration, cloud networking, identity and access management, Linux administration, command-line operations, troubleshooting, and responsible cleanup.

This repository serves as a technical portfolio of my practical work. Each completed lab explains 

* What I built.
* How I configured it. 
* Why the settings matter. 
* How I verified the results, and 
* What I would consider for a production environment. 
- **Before You Begin:** I highly recommend establishing budget alerts and cost monitoring before starting any hands-on AWS activity. The [AWS Billing, Budgets & Cost Management](Labs/Lab00-AWS-Billing-and-Cost-Management/AWS-Billing-and-Cost-Management-Lab.md) activity provides a step-by-step guide to configuring monthly budgets, spending alerts, automated cost anomaly detection, and monitoring Free Tier usage to help avoid unexpected charges.

The documentation is designed to be useful both as engineering evidence and as a reproducible learning reference.

![AWS](https://img.shields.io/badge/Platform-AWS-232F3E?style=flat-square&labelColor=FF9900)
![Focus](https://img.shields.io/badge/Focus-Cloud%20Engineering-232F3E?style=flat-square)

## Featured Capstone Projects

**[Capstone Project 01 — Awesome IT Support (AITS)](Labs/Capstone%20Project%2001/README.md)**

I designed, deployed and validated a highly available, Multi-AZ AWS architecture supporting an IT service management application, using AWS CloudFormation to automate infrastructure provisioning.

[View the complete project](Labs/Capstone%20Project%2001/README.md) · [Project highlights](#capstone-projects)

<p align="center">
  <a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/assets/AITS-Architecture-Explorer.html">
    <img src="assets/AITS-AWS-Architecture.gif" alt="AITS — AWS architecture walkthrough" width="100%">
  </a>
</p>

**[Launch Interactive Architecture Explorer](https://serkanyildirim-bysrkn.github.io/AWS-Training/assets/AITS-Architecture-Explorer.html)** · [Explore the complete AITS project](Labs/Capstone%20Project%2001/README.md) · [Video walkthrough](assets/AITS-AWS-Architecture.mp4)

Explore the architecture, service configurations, access controls and connected traffic paths. The interactive explorer presents the deployed design using official AWS icons, four focused views and both dark and light themes.

**[Capstone Project 02 — DocFlow Enterprise (AITS)](Labs/Capstone%20Project%2002/README.md)**

I designed, deployed and validated a secure serverless document-processing platform on AWS. DocFlow Enterprise combines an authenticated employee portal, asynchronous document text extraction, malware screening, individual document ownership, and controlled failure recovery. The same CloudFormation stack was progressively upgraded from the processing foundation to the final employee portal.

[View the complete project](Labs/Capstone%20Project%2002/README.md) · [Illustrated deployment and validation](Labs/Capstone%20Project%2002/docs/DEPLOYMENT.md) · [Project highlights](#capstone-project-02--docflow-enterprise-aits)

<p align="center">
  <a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2002/architecture/">
    <img src="Labs/Capstone%20Project%2002/architecture/DocFlow-AWS-Architecture.gif" alt="AITS DocFlow Enterprise — AWS architecture walkthrough" width="100%">
  </a>
</p>

**[Launch Interactive Architecture Explorer](https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2002/architecture/)** · [Explore DocFlow Enterprise](Labs/Capstone%20Project%2002/README.md) · [Video walkthrough](Labs/Capstone%20Project%2002/architecture/DocFlow-AWS-Architecture.mp4)

Explore the final architecture overview and three focused views: document processing, secure access (including GuardDuty malware protection), and reliable event-driven recovery. The project documentation includes real AWS screenshots and recordings of successful uploads, malware blocking, validation errors, and employee-isolation tests.

**[Capstone Project 03 — AITS Sentinel Cloud Security](Labs/Capstone%20Project%2003/README.md)**

I designed, deployed and validated an AWS security architecture integrating cloud activity auditing, sensitive-data discovery, department-based access governance, protected document viewing and real-time security notifications with the existing DocFlow Enterprise platform.

[View the complete project](Labs/Capstone%20Project%2003/README.md) · [Architecture and design decisions](Labs/Capstone%20Project%2003/docs/ARCHITECTURE.md)

<p align="center">
  <a href="https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2003/architecture/">
    <img src="Labs/Capstone%20Project%2003/architecture/Sentinel-AWS-Architecture.gif" alt="AITS Sentinel Cloud Security — AWS Architecture" width="100%">
  </a>
</p>

**[Launch Interactive Architecture Explorer](https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2003/architecture/)** · [Security and Governance](Labs/Capstone%20Project%2003/docs/SECURITY.md) · [Validation Results](Labs/Capstone%20Project%2003/docs/VALIDATION.md)

Explore the final AWS architecture through six interactive views covering cloud auditing, sensitive-data discovery, DocFlow integration, identity and access governance, and security monitoring.

## AWS Hands-On Labs

These labs covers the core AWS services, infrastructure configuration, security, automation, and architecture. 

To open hands-on guides for each lab click the lab name within the table.

### IAM, EC2 & AWS CLI

| Lab Title | Focus | Technical work |
| --- | --- | --- |
| [AWS CLI Lab](Labs/Lab01-AWS-CLI/AWS-CLI-LAB.md) | Amazon VPC, IAM, EC2, Linux, AWS CLI, Amazon S3 | Configure a multi-AZ VPC and EC2 CLI workstation, manage IAM and S3 through CLI, verify outputs, and clean up resources. |
| [Identity and Access Management (IAM)](Labs/Lab03-AWS-IAM/AWS-IAM-Lab.md) | IAM users, groups, permissions, MFA | Create IAM identities, assign permission policies, and examine administrative access and authentication. |
| [EC2 Key Pairs](Labs/Lab11-EC2-Key-Pairs/EC2-Key-Pairs-Lab.md) | Amazon EC2, RSA key pairs, SSH authentication | Create an RSA key pair, securely manage the private key, and verify passwordless SSH access to a Linux EC2 instance.|
| [Amazon EC2](Labs/Lab12-Amazon-EC2/Amazon-EC2-Lab.md) | EC2, Amazon Linux 2023, AMIs, security groups | Launch and configure an Amazon Linux instance, establish SSH connectivity, and verify instance and storage configuration. |
| [Elastic IP Addresses](Labs/Lab14-Elastic-IP-Addresses/Elastic-IP-Addresses-Lab.md) | EC2, Elastic IPs, public IPv4 networking | Allocate, associate, disassociate, and reassociate a static public IPv4 address while validating SSH connectivity. |
| [Windows EC2 and RDP](Labs/Lab15-Windows-EC2-RDP/Windows-EC2-RDP-Lab.md) | Windows Server 2025, EC2, RDP, security groups | Deploy Windows Server on EC2, retrieve administrator credentials, establish an RDP session, and verify the operating system and disk configuration. ||

### VPC Networking & Security

| Lab Title | Focus | Technical work |
| --- | --- | --- |
| [Network Access Control Lists](Labs/Lab21-Network-ACLs/Network-ACLs.md) | VPC, NACLs, subnet associations | Create and configure subnet-level network ACL rules and explore stateless filtering. |
| [NAT Gateway](Labs/Lab22-NAT-Gateway/NAT-Gateway.md) | NAT gateways, public/private subnets, route tables | Configure routing that allows private-subnet instances to initiate outbound internet connections. |
| [VPC Flow Logs](Labs/Lab23-VPC-Flow-Logs/VPC-Flow-Logs.md) | VPC networking, flow logs, CloudWatch Logs, S3 | Capture and inspect IP traffic metadata for VPC network interfaces. |

### Storage

| Lab Title | Focus | Technical work |
| --- | --- | --- |
| [Amazon S3 Buckets](Labs/Lab17-Amazon-S3/Amazon-S3-Object-Storage.md) | Amazon S3, buckets, objects, access settings | Create buckets and work with object storage and bucket configuration. |
| [S3 Static Website Hosting & CloudFront Distribution](Labs/Lab04-S3-Static-Website-and-CloudFront/S3-Static-Website-and-CloudFront-Lab.md) | Amazon S3, CloudFront, EC2, AWS WAF, IAM, AWS CLI | Deploy an Apache website on EC2, publish static content to S3, configure public-read website hosting, deliver the website globally over HTTPS using CloudFront, and monitor requests with AWS WAF. |
| [Amazon EBS & Snapshots](Labs/Lab13-Amazon-EBS-Snapshots/Amazon-EBS-Snapshots-Lab.md) | EBS, XFS, snapshots, data persistence, recovery | Create and attach EBS volumes, configure filesystems and persistent mounts, validate data retention, restore from snapshots, and verify file integrity using SHA-256. |
| [Amazon EFS](Labs/Lab24-Amazon-EFS/Amazon-EFS.md) | Amazon EFS, shared file systems, EC2 | Configure a shared file system that can be accessed from EC2 workloads. |

### Automation & Application Integration

| Lab Title | Focus | Technical work |
| --- | --- | --- |
| [EC2 User Data Bootstrapping](Labs/Lab02-EC2-Bootstrapping/EC2-Bootstrapping-Lab.md) | EC2 user data, Linux, Apache, S3 | Automate instance initialization, install a web server, and explore instance metadata and S3 integration. |
| [CloudFormation Automated Multi-Region Web Infrastructure](Labs/Lab09-CloudFormation-Multi-Region-Web/CloudFormation-Multi-Region-Web-Lab.md)| CloudFormation, templates, stacks | Create AWS infrastructure from a CloudFormation template and examine the resulting stack. |
| [Amazon SQS and SNS](Labs/Lab10-Amazon-SQS-SNS/Amazon-SQS-SNS-Lab.md)| SQS queues, SNS topics, subscriptions | Send and receive SQS messages and connect SNS notifications to subscribers. |
| [AWS Lambda for EBS Cleanup](Labs/Lab16-Lambda-EBS-Cleanup/AWS-Lambda-EBS-Cleanup-Lab.md) | AWS Lambda, Python, Boto3, IAM, EBS, CloudWatch | Automate controlled EBS cleanup using resource tags, least-privilege permissions, preview testing, explicit deletion approval, and CloudWatch verification. 

### Databases & Machine Learning

| Lab Title | Focus | Technical work |
| --- | --- | --- |
| [Amazon RDS — MySQL Database Lab](Labs/Lab05-Amazon-RDS-MySQL/RDS-MySQL-Lab.md) | Amazon RDS, MySQL, EC2, VPC, IAM, Security Groups | Deploy a managed MySQL database in private subnets, configure secure EC2-to-RDS connectivity, and verify database access using the MySQL CLI. |
| [Amazon DynamoDB](Labs/Lab19-Amazon-DynamoDB/Amazon-DynamoDB.md) | DynamoDB tables, queries, filters | Create a NoSQL table and practice querying and filtering its items. |
| [Amazon SageMaker Canvas](Labs/Lab20-Amazon-SageMaker/Amazon-SageMaker-AI.md) | SageMaker Canvas, no-code ML | Explore a no-code machine-learning workflow and interpret prediction limitations. |

### Monitoring, Auditing & Encryption

| Lab Title | Focus | Technical work |
| --- | --- | --- |
| [AWS CloudTrail — Auditing & Event Monitoring](Labs/Lab06-AWS-CloudTrail/AWS-CloudTrail-Lab.md) | AWS CloudTrail, S3, IAM, auditing | Configure a multi-Region trail, verify S3 log delivery, analyze Read/Write API events, and audit IAM user sign-in, password changes, and S3 tagging activity. |
| [CloudWatch Custom Metrics](Labs/Lab07-CloudWatch-Custom-Metrics/CloudWatch-Custom-Metrics-Lab.md) | Amazon CloudWatch, Amazon EC2, IAM, VPC, CloudWatch Agent, Amazon SNS | Build VPC networking, publish and graph custom EC2 memory metrics, and verify an SNS alarm email triggered by a real threshold breach. |
| [AWS KMS, CloudTrail & S3 Encryption](Labs/Lab18-AWS-KMS-CloudTrail-S3/AWS-KMS-CloudTrail-S3-Encryption.md) | AWS KMS, CloudTrail, S3, encryption | Explore key management, encryption, and auditing in an S3 workflow. |

### Load Balancing, DNS & Global Routing



| Lab Title | Focus | Technical work |
|---|---|---|
| [Elastic Load Balancing](Labs/Lab26-Elastic-Load-Balancing/AWS-Elastic-Load-Balancing-Lab.md) | Elastic Load Balancing, EC2, targets | Distribute incoming application traffic across compute targets and examine load-balancer configuration. |
| [Amazon Route 53 — Complete Multi-Region DNS Project](Labs/Lab08-Route53-Multi-Region-DNS/Route53-Multi-Region-DNS-Lab.md) | **Route 53, Cloudflare, EC2, Apache, DNS, health checks** | **Complete hands-on project covering DNS delegation, multi-Region infrastructure, failover, latency-based routing, geolocation, and verified browser/VPN tests.** |
| [Route 53 Failover Routing](Labs/Lab08-Route53-Multi-Region-DNS/Route53-Multi-Region-DNS-Lab.md#05-active-passive-failover-routing) | Amazon Route 53, DNS, health checks | Configure active-passive DNS routing and verify automatic failover and recovery. |
| [Route 53 Latency-Based Routing](Labs/Lab08-Route53-Multi-Region-DNS/Route53-Multi-Region-DNS-Lab.md#06-latency-based-routing) | Amazon Route 53, latency routing, Regions | Use latency-based DNS policies to select among application endpoints in different AWS Regions. |
| [Route 53 Geolocation Routing](Labs/Lab08-Route53-Multi-Region-DNS/Route53-Multi-Region-DNS-Lab.md#07-geolocation-and-default-routing) | Amazon Route 53, geolocation DNS | Apply country- and state-based geographic rules, configure a default record, and verify regional website selection. |
| [AWS Global Accelerator](Labs/Lab25-Global-Accelerator/AWS-Global-Accelerator.md) | Global Accelerator, EC2, global traffic | Explore global traffic routing through AWS Global Accelerator endpoints. |




## Capstone Projects

Capstone projects bring multiple AWS services together in end-to-end architectures, with emphasis on secure design, infrastructure automation, functional testing, and operational decisions.

### Capstone Project 01 — Awesome IT Support (AITS)

<p align="center">
  <a href="Labs/Capstone%20Project%2001/README.md">
    <img src="Labs/Capstone%20Project%2001/assets/project-banner.svg" alt="AITS — CloudOps Enterprise: AWS Solutions Architecture Capstone" width="100%">
  </a>
</p>

I designed and implemented **CloudOps Enterprise**, a restricted-access IT service request and incident management application on AWS. Rather than manually provisioning individual resources, I used a declarative AWS CloudFormation template to deploy an integrated infrastructure spanning two Availability Zones in `us-east-1`.

#### Architecture & Technical Achievements

| Architecture area | Implementation and validation |
| --- | --- |
| Infrastructure as Code | Provisioned 59 CloudFormation stack resources using a reusable YAML template and automated EC2 bootstrapping. |
| Networking | Implemented a Multi-AZ VPC with public and private subnets, NAT gateways, route tables, and S3 and DynamoDB gateway endpoints. |
| Compute & Resilience | Deployed private EC2 application servers behind an internal Application Load Balancer and an Auto Scaling group; demonstrated application continuity and automatic instance replacement during a controlled termination exercise. |
| Security & Access Control | Implemented CloudFront with a private VPC origin, HTTPS-only viewer access, AWS WAF IP restrictions and rate limiting, IAM roles, and Systems Manager Session Manager. Verified that access from a tested VPN connection was denied. |
| Data & Encryption | Used DynamoDB for persistent ticket records and private S3 storage for attachments, with AWS KMS encryption and data recovery controls. |
| Monitoring & Auditing | Verified CloudWatch metrics and alarms, CloudTrail audit log delivery, and SNS email subscription confirmation. |
| Application Validation | Tested ticket creation, status updates, attachment upload and download, and successful ticket creation following an instance failure. |

The project documentation includes the architecture design rationale, SVG and Mermaid diagrams, CloudFormation template, application source code, implementation evidence, testing results, security considerations, cost trade-offs, and deployment and cleanup guides.

**[Explore Capstone Project 01 — Complete Documentation](Labs/Capstone%20Project%2001/README.md)**

The labs also reinforce concepts relevant to the **AWS Certified Solutions Architect – Associate (SAA-C03)** exam.

## Disclaimer & Responsible Use

This repository is intended for educational purposes. Users are responsible for their own AWS configurations, security, and costs.

Please credit the original sources when sharing or adapting these materials.

[Read the full Disclaimer, Responsible Use & Attribution](DISCLAIMER.md)