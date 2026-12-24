"""Project-specific component copy. No deployment IDs, credentials or viewer addresses."""
D={}
def add(k,title,category,icon,overview,purpose,config,security,how):
 D[k]=dict(title=title,category=category,icon=icon,overview=overview,purpose=purpose,config=config,security=security,how=how)
add('users','Authorized viewers','Access','users',
 'The people permitted to access the AITS web application through its public CloudFront endpoint.',
 'Provide a controlled entry point for support ticket submission and viewing without exposing the application servers.',
 [['Entry point','CloudFront HTTPS endpoint'],['Transport','HTTPS 443'],['Access model','Approved IPv4 ranges']],
 'The edge WAF blocks IPv4 addresses outside the allowlist. This is network-level access control, not individual application authentication or tenant isolation.',
 ['The viewer sends an HTTPS request to CloudFront.','The global WAF evaluates the source address and rate.','CloudFront forwards an allowed request through the private VPC origin.'])
add('cloudfront','Amazon CloudFront','Global edge','cloudfront',
 'A managed content delivery network that accepts web requests at the AWS edge and routes them to an origin.',
 'Provide the public HTTPS entry point for the help desk while keeping the Application Load Balancer internal.',
 [['Viewer protocol','HTTPS only · HTTP/2 and HTTP/3'],['Origin','CloudFront VPC origin'],['Cache policy','Caching disabled'],['Methods','All seven standard HTTP methods'],['Origin read timeout','60 seconds']],
 'The default CloudFront TLS certificate protects viewer traffic; global WAF enforces the source allowlist and rate limit. The connection within the VPC uses HTTP, not end-to-end TLS.',
 ['Receive the viewer HTTPS request.','Apply global WAF rules at the edge.','Forward dynamic application traffic through the VPC origin to the internal ALB.'])
add('origin','CloudFront VPC origin','Private connectivity','cloudfront',
 'A CloudFront-managed private connection from the distribution to an internal origin inside the VPC.',
 'Avoid placing the ALB or application instances on the public internet.',
 [['Origin target','Internal Application Load Balancer'],['Origin protocol','HTTP only'],['Origin port','80'],['Origin read timeout','60 seconds']],
 'The ALB ingress permits CloudFront origin traffic via the AWS-managed origin-facing prefix list, with an optional service-managed security group configuration. No public ALB is required.',
 ['CloudFront resolves the configured VPC origin.','Service-managed private connectivity reaches the internal ALB.','The ALB forwards to healthy targets on port 8000.'])
add('global-waf','Global AWS WAF','Edge security','waf',
 'An AWS WAF web ACL associated with the CloudFront distribution.',
 'Enforce the approved IPv4 allowlist and reduce excessive request rates before traffic reaches the private application.',
 [['Scope','CLOUDFRONT'],['Default rate threshold','2,000 requests per IP / 300 seconds (approximate)'],['Managed common rules','Count mode by default'],['Observability','CloudWatch metrics and sampled requests']],
 'Unapproved source addresses and rate-limit violations are blocked. Count-mode common rules record matches rather than block by default; the body size rule is explicitly counted.',
 ['Evaluate the viewer source against the IP set.','Apply the rate-based rule.','Count common rule matches or enforce the configured mode, then allow eligible requests to continue.'])
add('regional-waf','Regional AWS WAF','Origin security','waf',
 'A regional WAF web ACL associated with the internal Application Load Balancer.',
 'Provide visibility into common web-attack patterns at the origin as a second security control.',
 [['Scope','REGIONAL'],['Association','Internal ALB'],['Default action','Allow'],['AWS common rules','Count only'],['Metrics','CloudWatch enabled; sampled requests disabled']],
 'This regional ACL observes common-rule matches. It does not replace the enforcing global WAF; the managed rules are not blocking in this configuration.',
 ['Inspect HTTP requests arriving at the ALB.','Count common rule matches.','Report metrics while the listener forwards permitted requests.'])
add('alb','Internal Application Load Balancer','Application delivery','alb',
 'A Layer 7 load balancer that distributes incoming HTTP requests across registered application instances.',
 'Provide a stable private origin and route requests to healthy servers across two Availability Zones.',
 [['Scheme','Internal IPv4'],['Listener','HTTP 80'],['Targets','Instance target group · HTTP 8000'],['Health probe','/health · every 20 s · timeout 5 s'],['Subnets','Private A and B']],
 'Only CloudFront origin-facing ingress is permitted on TCP 80. The ALB drops invalid HTTP header fields. EC2 targets accept port 8000 only from the ALB security group.',
 ['Receive the request from the VPC origin.','Evaluate the regional WAF when enabled.','Select a healthy EC2 target and forward the request on TCP 8000.'])
add('target-group','EC2 target group','Application delivery','alb',
 'The ALB target group defines which EC2 instances receive application requests.',
 'Decouple load balancing from the lifecycle of individual servers as the Auto Scaling group replaces or scales them.',
 [['Target type','Instance'],['Protocol / port','HTTP 8000'],['Probe','GET /health; HTTP 200'],['Timing','20 s interval; 5 s timeout'],['Thresholds','2 healthy / 3 unhealthy'],['Deregistration delay','30 seconds']],
 'The target security group restricts TCP 8000 to the ALB security group. The health endpoint checks the local process, not every downstream data service.',
 ['Auto Scaling registers instances.','The ALB evaluates health on each target.','The ALB sends new requests only to healthy targets under normal healthy-target routing.'])
for az,n in [('a',3),('b',4)]:
 add('ec2-'+az,'Amazon EC2 · us-east-1'+az,'Compute','instance',
 'A private Amazon Linux 2023 compute instance running the Flask help desk application behind Gunicorn.',
 'Handle web requests and access shared application data; having capacity in two Availability Zones avoids depending on a single server.',
 [['Availability Zone','us-east-1'+az],['Subnet',f'10.0.{n}.0/24 (private)'],['Instance type','t3.small (configured default)'],['Operating system','Amazon Linux 2023 · x86_64'],['App listener','Gunicorn · port 8000'],['Root volume','10 GiB encrypted gp3']],
 'No public IPv4 address or inbound SSH. App security group allows only TCP 8000 from the ALB. IMDSv2 is required and an IAM instance profile provides temporary credentials; outbound connectivity uses the subnet routes.',
 ['Receive a request from the ALB.','Gunicorn invokes Flask under a dedicated service user.','Read or write shared DynamoDB tickets and S3 attachments using gateway endpoints.','Return the response; logs and metrics support operational diagnosis.'])
add('vpc','AwesomeITS VPC','Networking','vpc',
 'An isolated IPv4 virtual network containing two public and two private subnets across two Availability Zones.',
 'Separate the private application plane from internet egress and define controlled routes to managed services.',
 [['Region','us-east-1'],['CIDR','10.0.0.0/16'],['Public subnets','10.0.1.0/24 · 10.0.2.0/24'],['Private subnets','10.0.3.0/24 · 10.0.4.0/24'],['DNS','Support and hostnames enabled']],
 'The ALB and EC2 instances remain private. Security groups control origin and application access. The architecture does not claim a custom restrictive network ACL.',
 ['Connect the private origin to the internal ALB.','Route the two private subnets to their local NAT gateways by default.','Prefer gateway-endpoint routes for regional S3 and DynamoDB traffic.'])
for az,pub,priv in [('a',1,3),('b',2,4)]:
 letter=az.upper()
 add('nat-'+az,'NAT gateway '+letter,'Internet egress','nat',
 'A managed IPv4 network address translation gateway in the public subnet of Availability Zone '+letter+'.',
 'Allow private application instances to reach package repositories and public APIs without giving them public IP addresses.',
 [['Availability Zone','us-east-1'+az],['Public subnet',f'10.0.{pub}.0/24'],['Private source subnet',f'10.0.{priv}.0/24'],['Address','Elastic IP assigned'],['Upstream route','Public route table → Internet gateway']],
 'NAT supports connections initiated from the private subnet; it does not publish inbound application listeners. S3 and DynamoDB use gateway endpoints instead when matching their service routes.',
 ['A private instance sends public-destination traffic to its AZ-specific default route.','NAT translates the source to its Elastic IP.','The Internet gateway provides outbound connectivity and return traffic follows the session.'])
 add('subnet-'+az,'Private subnet '+letter,'Networking','subnet',
 'The application subnet in Availability Zone '+letter+', containing private compute capacity and ALB connectivity.',
 'Place application resources away from direct public internet access while preserving cross-AZ availability.',
 [['AZ','us-east-1'+az],['CIDR',f'10.0.{priv}.0/24'],['Default route','NAT gateway '+letter],['Service routes','S3 and DynamoDB gateway endpoints']],
 'Instances are launched without public IPv4 addresses. The app security group permits only the ALB on TCP 8000. Routes do not directly target the Internet gateway.',
 ['Host private application instances and a load-balancer attachment.','Use service prefix routes for supported AWS data services.','Send other outbound IPv4 traffic to the local NAT gateway.'])
 add('route-'+az,'Private route table '+letter,'Networking','router',
 'The routing rules associated with private subnet '+letter+'.',
 'Keep internet egress local to the Availability Zone while bypassing NAT for the two supported regional data services.',
 [['Associated subnet',f'10.0.{priv}.0/24'],['Default IPv4 destination','0.0.0.0/0 → NAT '+letter],['More specific routes','S3 and DynamoDB gateway endpoints']],
 'A route determines the traffic path, not authorization. Security groups, IAM and storage policies still govern access.',
 ['Compare a packet’s destination with the route table.','Use a matching S3 or DynamoDB prefix-list route.','Otherwise route public IPv4 destinations through the AZ-specific NAT gateway.'])
add('igw','Internet gateway','Networking','igw',
 'A VPC attachment that provides connectivity between public-subnet resources and the internet.',
 'Support the public NAT gateways and satisfy the VPC connectivity requirements of the configured origin.',
 [['Attachment','AwesomeITS VPC'],['Public default route','0.0.0.0/0 → IGW'],['Used by','NAT gateway A and B']],
 'Private route tables do not point directly to the Internet gateway. The ALB and EC2 instances have no public application ingress.',
 ['Receive traffic from the NAT gateway using the public route table.','Forward outbound IPv4 traffic to the internet.','Return traffic reaches the connection’s public address and is translated by NAT.'])
for k,title,service in [('dynamo-endpoint','DynamoDB gateway endpoint','DynamoDB'),('s3-endpoint','S3 gateway endpoint','S3')]:
 add(k,title,'Private service routing','endpoint',
 f'A VPC gateway endpoint that installs service-specific routes for regional Amazon {service} traffic.',
 f'Allow both private EC2 application servers to reach {service} without using NAT gateways for matching regional service requests.',
 [['Endpoint type','Gateway'],['Region','us-east-1'],['Route associations','Both private route tables'],['Client transport','HTTPS']],
 'Gateway endpoints are route constructs, not proxy servers or interface endpoints. IAM still limits the application’s API actions and the destination service enforces its permissions.',
 [f'The application issues an HTTPS request to {service}.','The route table matches the AWS service prefix list.','The gateway endpoint routes the request to the managed regional service.'])
add('dynamodb','Amazon DynamoDB','Data persistence','dynamodb',
 'A fully managed NoSQL key-value and document database holding support ticket records.',
 'Keep durable ticket data independent of individual web servers and support efficient status-based queries.',
 [['Capacity mode','On demand (PAY_PER_REQUEST)'],['Partition key','TicketID · string'],['Global secondary index','StatusCreatedIndex'],['Index keys','TicketStatus + CreatedAt'],['Recovery','Point-in-time recovery enabled'],['Retention','Retained on stack deletion/replacement']],
 'Encrypted with the application customer-managed KMS key. The EC2 role is scoped to the application table and index; the gateway endpoint provides private routing, not authorization.',
 ['Flask generates a unique ticket ID and calls PutItem.','DynamoDB persists the record and projects it into the status index.','Status queries use the index, returning up to 50 matching records newest first.'])
add('s3','Amazon S3 · attachments','Object storage','s3',
 'A private object-storage bucket that stores attachment files separately from ticket metadata.',
 'Allow both servers to access the same attachment store while keeping DynamoDB records compact.',
 [['Versioning','Enabled'],['Default encryption','SSE-KMS · application key'],['S3 Bucket Key','Enabled'],['Noncurrent versions','Expire after 30 days'],['Incomplete multipart uploads','Abort after 7 days'],['Retention','Retained on stack deletion/replacement']],
 'All public-access-block controls are enabled, ownership is bucket owner enforced and insecure transport is denied. Scoped application permissions allow intended attachment operations only.',
 ['Flask validates the upload size and sanitizes the name.','Store the object through the S3 gateway endpoint.','Write the object key and filename to the ticket. If the ticket write fails, attempt compensating deletion.'])
add('kms','AWS KMS · application key','Encryption','kms',
 'A customer-managed symmetric AWS KMS key used by the application data services.',
 'Protect DynamoDB tickets and S3 attachments at rest under one application-specific key.',
 [['Key rotation','Enabled'],['Protected services','DynamoDB and attachments bucket'],['Key policy','Account IAM policy delegation'],['Retention','Retained on deletion/replacement']],
 'Access requires authorized IAM and key-policy permissions. The audit trail has a separate key, separating application data and audit encryption.',
 ['S3 and DynamoDB use the configured KMS key for encryption at rest.','AWS services perform integrated key operations as authorized.','The key is rotated according to enabled rotation settings.'])
add('asg','EC2 Auto Scaling group','Compute resilience','asg',
 'A managed group that maintains the required number of instances using a shared launch template.',
 'Distribute application capacity across two private subnets, replace failed instances and scale based on CPU utilization.',
 [['Minimum / desired / maximum','2 / 2 / 6 instances'],['Scaling target','Average ASG CPU 50%'],['Health check type','ELB'],['Grace period','900 seconds'],['Default warmup','180 seconds'],['Rolling update','One instance per batch; minimum 1 in service']],
 'New instances inherit private networking, the EC2 role, IMDSv2 and encrypted storage from the launch template. Replacement success depends on available capacity and successful bootstrap.',
 ['Observe desired capacity and health information.','Launch a replacement or adjust capacity using the launch template.','Register instances with the ALB target group; healthy targets serve requests.'])
add('cfn','AWS CloudFormation','Infrastructure deployment','cfn',
 'Declarative infrastructure as code for provisioning and updating the AITS AWS resources.',
 'Keep network, compute, data, access, encryption and monitoring settings repeatable and centrally defined.',
 [['Template','CloudOps Enterprise V3.1 · VPC origins'],['Region','us-east-1'],['Update strategy','Rolling ASG update with signals'],['Retained resources','Application/audit keys, table, buckets']],
 'Deployments require authorized AWS permissions and account prerequisites. Viewer CIDRs and optional alert email are supplied as parameters, not published in this explorer.',
 ['Evaluate parameters and resource dependencies.','Create VPC, routing, security, data, compute and delivery resources.','Wait for instance bootstrap signals and report stack completion or rollback.'])
add('iam-ssm','IAM and AWS Systems Manager','Identity & operations','ssm',
 'An EC2 instance role supplies temporary AWS credentials; Systems Manager Session Manager provides identity-based administrative access.',
 'Give application instances the permissions needed for scoped service calls and manage instances without inbound SSH.',
 [['Access','IAM instance profile'],['Credential source','IMDSv2 required'],['Administration','Session Manager'],['Inbound SSH','Not configured'],['Connectivity','Outbound service connectivity via NAT']],
 'Role permissions are scoped to intended application resources; operator access requires appropriate IAM authorization and a registered, reachable managed instance. No long-lived access keys are embedded.',
 ['The instance retrieves temporary credentials through IMDSv2.','The application uses those credentials for AWS API calls.','Authorized operators can start a Session Manager session without opening an inbound SSH port.'])
add('flow','VPC Flow Logs','Network observability','flow',
 'A VPC-level flow log capturing metadata about network traffic.',
 'Support network troubleshooting and inspection of accepted and rejected communications.',
 [['Scope','VPC'],['Traffic type','ALL'],['Aggregation','60 seconds'],['Destination','CloudWatch Logs'],['Log retention','14 days']],
 'A dedicated delivery role grants the flow-log service access to the log group. Flow logs record network metadata, not full packet contents.',
 ['Capture network-flow metadata from the VPC.','Aggregate records within configured intervals.','Deliver the records to CloudWatch Logs for investigation.'])
add('cloudwatch','Amazon CloudWatch','Observability','cloudwatch',
 'AWS monitoring combining service metrics, logs, dashboards and operational alarms.',
 'Observe application availability, target health, EC2 behavior, network flows and data-service throttling.',
 [['Log groups','Application/bootstrap and VPC flow'],['Retention','14 days'],['EC2 monitoring','Detailed monitoring enabled'],['Alarms','Healthy targets, unhealthy targets, target 5XX, DynamoDB write throttles'],['Notification target','SNS operations topic']],
 'Metrics and logs are accessed through authorized IAM permissions. Operational alarms are separate from the ASG CPU target-tracking policy.',
 ['Collect application logs, VPC flow records and AWS service metrics.','Evaluate alarms and display metrics on the operations dashboard.','Send alarm or recovery state notifications to SNS.'])
add('sns','Amazon SNS · operations alerts','Notifications','sns',
 'A managed publish/subscribe service that delivers alarm notifications to confirmed subscribers.',
 'Notify authorized operators when CloudWatch detects or clears a monitored operational issue.',
 [['Topic','AITS operations alerts'],['Publisher','CloudWatch alarm actions'],['Subscription','Optional email; requires confirmation'],['Message type','Alarm state notifications']],
 'Subscription confirmation is required. The notification recipient and topic access are governed by the configured deployment and IAM permissions.',
 ['CloudWatch evaluates alarm thresholds.','An alarm state transition publishes to the operations topic.','SNS delivers the notification to confirmed email subscribers.'])
add('trail','AWS CloudTrail','Audit','trail',
 'A multi-Region trail recording AWS API management events.',
 'Maintain an independent audit record of changes and administrative activity across AWS services.',
 [['Trail scope','Multi-Region; global service events included'],['Event selectors','Read and write management events'],['Logging','Enabled when configured'],['Integrity','Log file validation enabled'],['Destination','Separate audit S3 bucket']],
 'CloudTrail log files use a dedicated KMS key. The audit bucket policy restricts delivery and denies insecure transport. This is management-event logging, not all application requests or object data events.',
 ['Capture eligible AWS API management activity.','Validate and encrypt delivered log files.','Deliver the audit records to the separate S3 bucket.'])
# Detailed views: application and operations components.
add('flask','Flask application','Ticket processing','code',
 'A Python web application running behind Gunicorn on both EC2 instances.',
 'Implement the help desk form, ticket workflow, attachment handling and status filtering.',
 [['Runtime','Python / Flask · Gunicorn'],['Listener','TCP 8000'],['Persistence','DynamoDB and S3'],['Initial ticket status','Set by application'],['Health route','/health']],
 'The process runs as a dedicated service user. IMDSv2-backed role credentials authorize AWS calls. The application is network-restricted, rather than individually authenticated.',
 ['Parse submitted form fields.','Generate a unique ticket ID and optionally upload a file.','Write the record to DynamoDB and return a web response.'])
add('boto3','Boto3 client','Service integration','role',
 'The Python AWS SDK used by the Flask application to call AWS APIs.',
 'Allow the application to interact with DynamoDB and S3 without embedding long-lived AWS credentials.',
 [['Credential provider','EC2 instance profile'],['Transport','HTTPS'],['API examples','PutItem, Query, PutObject'],['Network','Regional gateway endpoints']],
 'Temporary role credentials are retrieved from instance metadata with IMDSv2 required. IAM policy scopes applicable table, index, bucket and object actions.',
 ['Obtain temporary credentials.','Sign a service API request.','Send it to the matching regional service endpoint over HTTPS.'])
add('upload','Upload request','Ticket processing','code',
 'An incoming multipart request that contains a support ticket and optional attachment.',
 'Validate attachments and create a safe object reference before the final ticket record is committed.',
 [['Maximum request size','5 MiB (whole request)'],['Filename handling','Sanitized before object key construction'],['Destination','Private attachments bucket']],
 'The request limit is not a guarantee that a full 5 MiB file will fit, since multipart overhead counts. Files are stored privately and do not use public object ACLs.',
 ['Accept a permitted form submission.','Apply Flask’s request-size limit and sanitize the filename.','Store the object through the S3 gateway endpoint.'])
add('response','Application response','Ticket processing','document',
 'The response logic completes the ticket workflow after an attachment is stored.',
 'Associate the uploaded object with the ticket so both application servers can retrieve the same record metadata.',
 [['Attachment reference','S3 object key and filename'],['Database operation','Ticket PutItem'],['Failure behavior','Best-effort object deletion if ticket write fails']],
 'Metadata and objects are not committed as a distributed transaction. Compensating deletion is best-effort; the private bucket and encryption settings still apply.',
 ['Store the object first.','Add its object key and filename to the ticket.','Commit the ticket record, or attempt cleanup if the record write fails.'])
add('status-filter','Status filter','Ticket retrieval','users',
 'An application UI control allowing the viewer to select a ticket status.',
 'Avoid scanning the entire tickets table to display a specific status.',
 [['Filter','TicketStatus'],['Query path','StatusCreatedIndex'],['Display order','Newest first']],
 'Access follows the same viewer and application security model. The filter is not a user- or tenant-level authorization boundary.',
 ['Select a ticket status in the interface.','Send the filter to Flask.','The application queries the status index.'])
add('query','Application query','Ticket retrieval','code',
 'The application’s Boto3 Query operation against the DynamoDB global secondary index.',
 'Retrieve the matching status records in creation order efficiently.',
 [['Index','StatusCreatedIndex'],['Partition condition','TicketStatus matches filter'],['Sort direction','Descending CreatedAt'],['Limit','50 records']],
 'The scoped instance role authorizes the query. GSI reads are eventually consistent, not guaranteed strongly consistent.',
 ['Use the selected status as the partition-key condition.','Query the index with descending sort order.','Return up to 50 matching records for rendering.'])
add('gsi','StatusCreatedIndex','Data indexing','gsi',
 'A DynamoDB global secondary index with status and creation time as its key schema.',
 'Enable status-filtered lists ordered by creation time without a full-table scan.',
 [['Partition key','TicketStatus · string'],['Sort key','CreatedAt · string'],['Projection','ALL'],['Read consistency','Eventually consistent']],
 'The application’s table/index IAM policy applies. Indexed records share the table’s encryption configuration.',
 ['DynamoDB maintains the index as table items change.','The application supplies a status key.','Results can be ordered using the CreatedAt sort key.'])
add('ticket-list','Ticket list','Ticket retrieval','document',
 'The web application’s list of support tickets returned by the status query.',
 'Show the most recently created matching tickets to the viewer.',
 [['Maximum query results','50 records'],['Ordering','Newest first'],['Data source','DynamoDB GSI']],
 'The list uses the approved viewer access model. It does not implement individual user or tenant isolation.',
 ['Read the queried records.','Render matching ticket information and attachment metadata.','Return the resulting web page through the ALB and CloudFront.'])
add('unavailable','Target unavailable','Compute recovery','instance',
 'An application target that is no longer healthy or has been terminated.',
 'Demonstrate how the architecture isolates a failed application server and restores desired capacity.',
 [['Normal desired capacity','2 instances'],['Health signals','EC2 / ELB'],['Recovery mechanism','Auto Scaling replacement']],
 'Health checks focus on the application process. One server termination was tested; this is not proof of whole-AZ recovery or a formal availability SLA.',
 ['Detect target unavailability.','Route new requests to a remaining healthy target where available.','Auto Scaling restores desired capacity, subject to bootstrap and resource availability.'])
add('launch','EC2 launch template','Compute provisioning','ec2',
 'An EC2 launch configuration defining the machine image, storage, networking, instance profile and bootstrap process.',
 'Keep replacement or scaled instances consistent with the intended AITS application configuration.',
 [['AMI','Latest Amazon Linux 2023 x86_64 SSM parameter'],['Default type','t3.small'],['Root volume','10 GiB gp3 · encrypted'],['Monitoring','Detailed EC2 monitoring'],['Bootstrap','User data; install dependencies and app']],
 'Private interfaces, encrypted root disk and required IMDSv2 are defined. Dependencies and latest AMI are not pinned to a fully immutable release.',
 ['Launch the instance with the selected AMI and profile.','Install packages and configure the service under a dedicated user.','Run health and application checks and signal CloudFormation on successful bootstrap.'])
add('registration','Target registration','Compute recovery','alb',
 'The process that registers new application instances with the ALB target group and evaluates their health.',
 'Bring replacement capacity into traffic rotation only after successful target-health checks.',
 [['Port','HTTP 8000'],['Probe','/health · HTTP 200'],['Check interval','20 seconds'],['Timeout','5 seconds'],['Thresholds','2 healthy / 3 unhealthy']],
 'Only the ALB security group may connect to port 8000. Local health checks confirm the process, not every downstream service.',
 ['Auto Scaling attaches the new instance to the target group.','ALB polls the health path.','Upon passing the configured healthy threshold, the registered target becomes eligible for normal traffic.'])
add('metrics','Service metrics','Observability','cloudwatch',
 'Operational measurements generated by the application infrastructure and AWS managed services.',
 'Monitor signals related to application targets, EC2 performance, HTTP errors and data throttling.',
 [['ALB','HealthyHostCount, UnHealthyHostCount, target 5XX'],['DynamoDB','WriteThrottleEvents'],['EC2','Detailed monitoring'],['Destination','CloudWatch dashboard and alarms']],
 'Metrics are not application traffic contents. Access is controlled by AWS IAM, and alarm thresholds are defined separately from scaling policies.',
 ['AWS services report measurements.','CloudWatch aggregates them across the configured metric dimensions.','Alarms and dashboards use the resulting signals.'])
add('alarms','CloudWatch alarms','Observability','alarm',
 'Metric-threshold rules that detect configured operational conditions.',
 'Notify operations of unhealthy capacity, errors or write throttling.',
 [['Healthy target alarm','Below 2 for two 60 s periods'],['Unhealthy target alarm','At least 1 for two 60 s periods'],['Target 5XX alarm','At least 5 for two 60 s periods'],['DynamoDB throttle alarm','At least 1 for two 60 s periods'],['Actions','SNS on alarm and OK']],
 'Three alarms treat missing data as not breaching; the low healthy-target alarm treats missing data as breaching. Alarm events do not substitute for incident investigation.',
 ['Evaluate metrics at one-minute periods.','Transition alarm state when configured evaluation conditions are met.','Publish notifications to SNS and use logs/dashboard to investigate.'])
add('email','Operations email','Notifications','email',
 'A confirmed Amazon SNS email subscription for operational notifications.',
 'Inform the operator of alarm state changes without requiring continuous dashboard monitoring.',
 [['Protocol','Email'],['Source','AITS operations SNS topic'],['Activation','Recipient confirmation required']],
 'The recipient address is intentionally not included. Delivery and access depend on the subscription and the operator’s authorization.',
 ['SNS receives the CloudWatch alarm notification.','SNS delivers to the confirmed subscription.','The operator investigates using CloudWatch and authorized Session Manager access.'])
add('api-activity','AWS API activity','Audit','trail',
 'Management-plane operations made against AWS services, such as provisioning or configuration changes.',
 'Provide an independent record of administrative actions for later review.',
 [['Event type','Read/write management events'],['Coverage','All enabled trail Regions'],['Global events','Included']],
 'Only configured management events are included; application traffic, object-level activity and data events are not all captured by this trail.',
 ['Record eligible AWS API activity.','CloudTrail assembles event records.','The trail delivers the encrypted files to its audit bucket.'])
add('audit-key','AWS KMS · audit key','Audit encryption','kms',
 'A separate customer-managed key dedicated to CloudTrail log encryption.',
 'Separate the protection of audit records from the application data key.',
 [['Key rotation','Enabled'],['Consumer','CloudTrail'],['Retention','Retained on stack deletion/replacement']],
 'The key policy authorizes the trail’s required encryption operations and account IAM controls. It is separate from the application KMS key.',
 ['CloudTrail prepares log files.','Use the dedicated audit key for SSE-KMS.','Deliver encrypted trail files to the audit bucket.'])
add('audit-bucket','Amazon S3 · audit bucket','Audit storage','bucket',
 'A private S3 bucket used independently for CloudTrail log files.',
 'Retain management-event audit records outside the application data bucket.',
 [['Versioning','Enabled'],['Bucket default encryption','SSE-S3'],['Delivered CloudTrail files','SSE-KMS using audit key'],['Ownership','Bucket owner enforced'],['Retention','Retained on stack deletion/replacement']],
 'Public access is blocked and insecure transport is denied. The delivery policy restricts CloudTrail to the intended source and account path.',
 ['Receive authorized CloudTrail log delivery.','Persist and version audit objects.','Authorized operators can review records and validate delivered log integrity.'])

if __name__=='__main__':
 import json
 from pathlib import Path
 Path(__file__).with_name('components.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
 print(len(D),'component explanations')
