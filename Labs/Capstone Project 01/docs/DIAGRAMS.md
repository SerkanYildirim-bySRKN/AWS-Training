# Architecture diagrams

[Interactive Architecture Explorer](https://serkanyildirim-github.github.io/AWS-Training/assets/AITS-Architecture-Explorer.html) · [Official AWS icon diagram collection](../architecture/official-aws-icons/README.md)

The interactive explorer and new official icon views complement the original engineering diagrams below.


All diagrams correspond to the deployed architecture or the explicitly labeled resilience exercise. Solid connectors denote request/data/workflow paths; dashed connectors denote associations, lifecycle, configuration, monitoring or encryption relationships. These are logical diagrams, not physical AWS network paths. The standalone SVGs are editable vector assets; the Mermaid and Graphviz DOT sources provide alternate logical layouts rather than pixel-identical reproductions.

## solution-architecture

CloudOps Enterprise | AWS solution architecture — Multi-AZ private compute • controlled HTTPS entry • persistent data.

[Standalone SVG](../architecture/solution-architecture.svg) · [Editable Mermaid](../architecture/solution-architecture.mmd)

```mermaid
flowchart TB
  subgraph vpc["VPC 10.0.0.0/16 • us-east-1"]
    igw["Internet gateway"]
    natA["NAT gateway A<br/>Public 10.0.1.0/24"]
    natB["NAT gateway B<br/>Public 10.0.2.0/24"]
    alb["Internal ALB<br/>Private subnets A + B"]
    a["EC2 A • t3.small<br/>Private 10.0.3.0/24"]
    b["EC2 B • t3.small<br/>Private 10.0.4.0/24"]
    ep["S3 + DynamoDB<br/>Gateway endpoints"]
  end
  subgraph region["Regional data and operational services"]
    db["DynamoDB<br/>Tickets + GSI + PITR"]
    s3["S3 attachments<br/>Versioned • private"]
    key["Data KMS key"]
    cw["CloudWatch<br/>Metrics • logs • alarms"]
    sns["SNS<br/>Email subscription"]
    trail["CloudTrail<br/>Multi-region management events"]
    audit["S3 audit bucket<br/>Versioned"]
    akey["Audit KMS key"]
    ssm["Systems Manager<br/>Session Manager"]
    rwaf["Regional WAF<br/>CRS Count"]
    asg["Auto Scaling + launch template<br/>Min 2 / desired 2 / max 6"]
  end
  user["Approved IPv4 viewers"]
  cf["CloudFront<br/>HTTPS only • caching disabled"]
  waf["Global WAF<br/>IP allowlist + rate limit • CRS Count"]
  origin["CloudFront VPC origin<br/>Private HTTP :80"]
  user -->|"HTTPS 443"| cf
  waf -. "associated" .-> cf
  cf -->|"forward"| origin
  origin -->|"HTTP 80"| alb
  rwaf -. "associated" .-> alb
  alb -->|"HTTP 8000"| a
  alb -->|"HTTP 8000"| b
  asg -. "manage" .-> a
  asg -. "manage" .-> b
  a -->|"AWS API"| ep
  b -->|"AWS API"| ep
  ep --> db
  ep --> s3
  a -. "egress" .-> natA
  b -. "egress" .-> natB
  natA -.-> igw
  natB -.-> igw
  key -. "encrypt" .-> db
  key -. "encrypt" .-> s3
  asg -. "metrics" .-> cw
  alb -. "metrics" .-> cw
  cw -. "app alarms" .-> sns
  trail -->|"log delivery"| audit
  akey -. "trail SSE-KMS" .-> audit
  ssm -. "manage" .-> a
  ssm -. "manage" .-> b
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class user neutral;
  class cf edge;
  class waf sec;
  class origin edge;
  class igw net;
  class natA net;
  class natB net;
  class alb edge;
  class rwaf sec;
  class a compute;
  class b compute;
  class asg compute;
  class ep net;
  class db data;
  class s3 storage;
  class key sec;
  class cw ops;
  class sns ops;
  class trail ops;
  class audit storage;
  class akey sec;
  class ssm ops;
```

## cloudformation

Infrastructure as Code | deployment flow — One declarative template • resource orchestration • repeatability.

[Standalone SVG](../architecture/cloudformation.svg) · [Editable Mermaid](../architecture/cloudformation.mmd)

```mermaid
flowchart TB
  params["Parameters + tags<br/>AZs • instance type • viewer CIDRs"]
  yaml["CloudFormation YAML<br/>59 resource definitions"]
  change["Standard change set<br/>Review + validate"]
  stack["AwesomeITS stack<br/>Execute dependencies"]
  net["VPC • routes • endpoints"]
  compute["ALB • launch template • ASG"]
  data["DynamoDB • S3 • KMS"]
  sec["CloudFront • WAF • IAM"]
  obs["Logs • trail • alarms • SNS"]
  signal["EC2 User Data + cfn-signal<br/>Local health and root page"]
  done["CREATE_COMPLETE<br/>59 resources • 18 outputs"]
  params --> yaml
  yaml --> change
  change -->|"execute"| stack
  stack --> net
  stack --> compute
  stack --> data
  stack --> sec
  stack --> obs
  compute -->|"bootstrap"| signal
  signal -->|"creation signal"| done
  net -.-> done
  data -.-> done
  sec -.-> done
  obs -.-> done
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class params neutral;
  class yaml ops;
  class change ops;
  class stack ops;
  class net net;
  class compute compute;
  class data data;
  class sec sec;
  class obs ops;
  class signal compute;
  class done neutral;
```

## networking

Networking | two Availability Zones — Public NAT egress • private ALB and EC2 • gateway endpoints.

[Standalone SVG](../architecture/networking.svg) · [Editable Mermaid](../architecture/networking.mmd)

```mermaid
flowchart TB
  subgraph azA["us-east-1a"]
    natA["NAT A + EIP<br/>10.0.1.0/24"]
    a["EC2 A<br/>10.0.3.0/24"]
    ra["Private route table A<br/>Default → NAT A"]
  end
  subgraph azB["us-east-1b"]
    natB["NAT B + EIP<br/>10.0.2.0/24"]
    b["EC2 B<br/>10.0.4.0/24"]
    rb["Private route table B<br/>Default → NAT B"]
  end
  cf["CloudFront VPC origin"]
  internet["Internet / AWS public APIs"]
  igw["Internet gateway"]
  pub["Shared public route table<br/>0.0.0.0/0 → IGW"]
  alb["Internal ALB<br/>Nodes in both private subnets"]
  ep["Gateway endpoints<br/>S3 + DynamoDB prefix routes"]
  services["S3 / DynamoDB regional APIs"]
  cf -->|"HTTP 80"| alb
  alb -->|"8000"| a
  alb -->|"8000"| b
  a -->|"egress"| ra
  b -->|"egress"| rb
  ra -->|"default"| natA
  rb -->|"default"| natB
  natA --> pub
  natB --> pub
  pub --> igw
  igw --> internet
  ra -->|"service routes"| ep
  rb -->|"service routes"| ep
  ep --> services
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class cf edge;
  class internet neutral;
  class igw net;
  class pub net;
  class natA net;
  class natB net;
  class alb edge;
  class a compute;
  class b compute;
  class ra net;
  class rb net;
  class ep net;
  class services data;
```

## security

Security | layered request controls — IPv4 access policy • private origin • identity-based administration.

[Standalone SVG](../architecture/security.svg) · [Editable Mermaid](../architecture/security.mmd)

```mermaid
flowchart TB
  u["Viewer IPv4 / HTTPS"]
  ip["Global WAF rule 1<br/>NOT approved IP set"]
  rate["Rule 2<br/>2,000 / IP / 5 min"]
  crs["Rule 3<br/>AWS Common Rules Count"]
  deny["BLOCK"]
  cf["Default Allow → CloudFront"]
  origin["Private VPC origin<br/>HTTP 80 • managed prefix list"]
  reg["Regional WAF<br/>Count • default Allow"]
  alb["Internal ALB"]
  ec2["EC2 SG<br/>8000 from ALB SG only"]
  ssm["Session Manager<br/>No inbound SSH"]
  role["EC2 instance profile<br/>Scoped API access"]
  data["DynamoDB / S3 / KMS"]
  u --> ip
  ip -->|"unapproved"| deny
  ip -->|"approved"| rate
  rate -->|"over limit"| deny
  rate -->|"within limit"| crs
  crs -->|"non-terminating result"| cf
  cf --> origin
  origin --> alb
  reg -. "associated" .-> alb
  alb -->|"HTTP 8000"| ec2
  ssm -. "admin" .-> ec2
  role -. "credentials" .-> ec2
  ec2 -->|"authorized APIs"| data
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class u neutral;
  class ip sec;
  class rate sec;
  class crs sec;
  class deny sec;
  class cf edge;
  class origin net;
  class reg sec;
  class alb edge;
  class ec2 compute;
  class ssm ops;
  class role sec;
  class data data;
```

## compute

Compute | load balancing and lifecycle — Health-aware routing • replaceable servers • CPU target tracking.

[Standalone SVG](../architecture/compute.svg) · [Editable Mermaid](../architecture/compute.mmd)

```mermaid
flowchart TB
  origin["CloudFront VPC origin"]
  alb["Internal ALB • listener 80"]
  tg["Target group • HTTP 8000<br/>/health • 200"]
  a["EC2 A • private AZ A"]
  b["EC2 B • private AZ B"]
  asg["Auto Scaling Group<br/>2 / 2 / 6"]
  lt["Launch template<br/>AL2023 • IAM • IMDSv2 • User Data"]
  cpu["CloudWatch CPU metric<br/>Target 50%"]
  data["DynamoDB + S3<br/>Persistent state"]
  origin --> alb
  alb --> tg
  tg -->|"healthy target"| a
  tg -->|"healthy target"| b
  tg -. "ELB health" .-> asg
  lt -. "launch config" .-> asg
  cpu -. "scaling policy" .-> asg
  asg -. "manage" .-> a
  asg -. "manage" .-> b
  a --> data
  b --> data
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class origin edge;
  class alb edge;
  class tg edge;
  class a compute;
  class b compute;
  class asg compute;
  class lt compute;
  class cpu ops;
  class data data;
```

## application-flow

Application | ticket lifecycle — Flask + Gunicorn + Boto3 • stateless compute.

[Standalone SVG](../architecture/application-flow.svg) · [Editable Mermaid](../architecture/application-flow.mmd)

```mermaid
flowchart TB
  browser["Authorized browser"]
  app["Flask / Gunicorn<br/>HTTP 8000"]
  create["POST /tickets<br/>Validate fields • generate ID"]
  upload["Optional attachment<br/>Private S3 object"]
  db["DynamoDB item<br/>Conditional PutItem"]
  query["GET /<br/>GSI status + recent 50"]
  status["POST /tickets/{id}/status<br/>Conditional UpdateItem"]
  download["GET /tickets/{id}/attachment<br/>GetItem then GetObject"]
  result["Rendered ticket list / file<br/>303 redirect after writes"]
  browser --> app
  app -->|"create"| create
  create -->|"if attached"| upload
  upload -->|"metadata"| db
  create -->|"no file"| db
  app -->|"list"| query
  query -. "Query GSI" .-> db
  app -->|"update"| status
  status --> db
  app -->|"download"| download
  download -. "lookup" .-> db
  download -. "retrieve" .-> upload
  db --> result
  download -->|"file response"| result
  query --> result
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class browser neutral;
  class app compute;
  class create compute;
  class upload storage;
  class db data;
  class query compute;
  class status compute;
  class download compute;
  class result neutral;
```

## data-architecture

Data | persistence and encryption — Shared storage independent of compute lifecycle.

[Standalone SVG](../architecture/data-architecture.svg) · [Editable Mermaid](../architecture/data-architecture.mmd)

```mermaid
flowchart TB
  app["EC2 application instances<br/>Boto3 + scoped IAM role"]
  ep["Gateway endpoints"]
  table["DynamoDB Tickets<br/>TicketID • on-demand • PITR"]
  gsi["StatusCreatedIndex<br/>TicketStatus + CreatedAt"]
  s3["S3 attachments<br/>Private • versioned • SSE-KMS"]
  key["Data KMS key<br/>Rotation enabled"]
  trail["CloudTrail"]
  audit["S3 audit bucket<br/>SSE-S3 default"]
  akey["Separate audit KMS key<br/>Trail log SSE-KMS"]
  app -->|"API calls"| ep
  ep -->|"tickets + metadata"| table
  ep -->|"file data"| s3
  table -. "index" .-> gsi
  key -. "encrypt" .-> table
  key -. "encrypt" .-> s3
  trail -->|"encrypted log objects"| audit
  akey -. "encrypt" .-> trail
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class app compute;
  class ep net;
  class table data;
  class gsi data;
  class s3 storage;
  class key sec;
  class trail ops;
  class audit storage;
  class akey sec;
```

## self-healing

Resilience | controlled instance termination — Observed application continuity and automatic capacity recovery.

[Standalone SVG](../architecture/self-healing.svg) · [Editable Mermaid](../architecture/self-healing.mmd)

```mermaid
flowchart TB
  start["Initial state<br/>2 healthy targets"]
  old["AZ A • original EC2<br/>i-038c27ce0871fa919"]
  survivor["AZ B • existing EC2<br/>i-0b45f3d749e04e9b5"]
  dead["Original terminated<br/>No manual replacement"]
  ticket["New ticket created<br/>AITS-D1FA3CF1FAE9"]
  asg["ASG detects capacity loss<br/>Desired capacity stays 2"]
  new["AZ A • replacement EC2<br/>i-0b4bc7741320d8937"]
  cw["CloudWatch target metrics<br/>Healthy count 2 → 1 → 2"]
  end["Two running instances<br/>Target capacity recovered"]
  start --> old
  start --> survivor
  old -->|"terminate"| dead
  survivor -->|"serves request"| ticket
  dead --> asg
  asg -->|"automatic launch"| new
  new -. "health telemetry" .-> cw
  ticket -.-> end
  cw --> end
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class start neutral;
  class old compute;
  class survivor compute;
  class dead sec;
  class ticket data;
  class asg compute;
  class new compute;
  class cw ops;
  class end neutral;
```

## observability

Operations | metrics, logs and audit — Monitoring • alarm actions • confirmed email subscription.

[Standalone SVG](../architecture/observability.svg) · [Editable Mermaid](../architecture/observability.mmd)

```mermaid
flowchart TB
  alb["ALB metrics<br/>Health • requests • 5XX"]
  ec2["EC2 / ASG CPU"]
  ddb["DynamoDB metrics<br/>Write throttles"]
  logs["App + bootstrap logs<br/>CloudWatch agent"]
  flow["VPC Flow Logs<br/>ALL traffic"]
  cw["CloudWatch<br/>Dashboard • 14-day log groups"]
  alarms["Four application alarms"]
  scaling["Two target-tracking alarms"]
  sns["SNS topic"]
  email["Confirmed email subscription<br/>Alarm delivery not tested"]
  asg["Auto Scaling policy"]
  api["AWS management API activity"]
  trail["Multi-region CloudTrail"]
  audit["S3 audit bucket<br/>KMS log encryption + validation"]
  alb -->|"metrics"| cw
  ec2 -->|"metrics"| cw
  ddb -->|"metrics"| cw
  logs -. "configured" .-> cw
  flow -. "configured" .-> cw
  cw --> alarms
  cw --> scaling
  alarms -. "configured action" .-> sns
  sns -. "subscription" .-> email
  scaling -. "scale in / out" .-> asg
  api --> trail
  trail -->|"verified delivery"| audit
  classDef edge fill:#182638,stroke:#A879D6,color:#F3F6FA,stroke-width:1.5px;
  classDef sec fill:#182638,stroke:#E36B7E,color:#F3F6FA,stroke-width:1.5px;
  classDef compute fill:#182638,stroke:#FFB454,color:#F3F6FA,stroke-width:1.5px;
  classDef net fill:#182638,stroke:#72C4B2,color:#F3F6FA,stroke-width:1.5px;
  classDef data fill:#182638,stroke:#79B8F3,color:#F3F6FA,stroke-width:1.5px;
  classDef storage fill:#182638,stroke:#8CCB7B,color:#F3F6FA,stroke-width:1.5px;
  classDef ops fill:#182638,stroke:#E28CC8,color:#F3F6FA,stroke-width:1.5px;
  classDef neutral fill:#182638,stroke:#A7B9CE,color:#F3F6FA,stroke-width:1.5px;
  class alb edge;
  class ec2 compute;
  class ddb data;
  class logs ops;
  class flow net;
  class cw ops;
  class alarms ops;
  class scaling ops;
  class sns ops;
  class email neutral;
  class asg compute;
  class api neutral;
  class trail ops;
  class audit storage;
```
