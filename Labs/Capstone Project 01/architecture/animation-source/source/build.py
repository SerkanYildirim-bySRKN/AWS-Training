from pathlib import Path
import base64,json,html,os
os.chdir(Path(__file__).resolve().parent.parent)
logo=base64.b64encode(Path('source/logo.png').read_bytes()).decode()
B,G,O,P,R='#65cdff','#51e4b4','#ffb453','#cd9afa','#ff778a'
art={p.stem:base64.b64encode(p.read_bytes()).decode() for p in Path("source/icons").glob("*.svg")}
# Map each resource card to the official icon extracted from the supplied set.
services={
 'users':['Users','Status filter'],
 'cloudfront':['CloudFront'], 'origin':['VPC origin'],
 'waf':['Regional WAF','Global WAF'],
 'alb':['Internal ALB','Application Load Balancer','EC2 target group','Target registration'],
 'instance':['EC2  ·','Target unavailable'],
 'ec2':['Launch template'],
 's3':['Amazon S3'],
 'bucket':['Attachments bucket','Audit bucket'],
 'endpoint':['S3 route','DynamoDB route','DynamoDB endpoint','S3 endpoint'],
 'dynamodb':['Amazon DynamoDB'],
 'table':['Tickets table'],
 'gsi':['StatusCreatedIndex'],
 'kms':['AWS KMS','Log encryption'], 'nat':['NAT '], 'igw':['IGW','Internet gateway'],
 'cfn':['CloudFormation'], 'ssm':['IAM and SSM'], 'flow':['Flow Logs'],
 'alarm':['CloudWatch alarms'], 'cloudwatch':['CloudWatch','Service metrics'],
 'sns':['SNS','Amazon SNS'], 'email':['Email'],
 'trail':['CloudTrail','AWS API activity'], 'subnet':['Private subnet'],
 'router':['Private route table'], 'asg':['Auto Scaling group'],
 'role':['Boto3 client'], 'code':['Flask application','Application query','Upload request'],
 'document':['Application response','Ticket list']}
def icon(name,x,y,w=38):
 return f'<image x="{x}" y="{y}" width="{w}" height="{w}" xlink:href="data:image/svg+xml;base64,{art[name]}"/>'
def rect(x,y,w,h,f,s='none',r=12):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}"/>'
def t(x,y,a,z=18,c='#f3f8ff',b=600):return f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" font-weight="{b}">{html.escape(a)}</text>'
def box(x,y,w,title,desc,i,c,h=112,id=''):
 global body
 name=next((n for n,labels in services.items() if any(title.startswith(a) for a in labels)),None)
 body+=f'<g id="{id or str(x)+"g"+str(y)}">'+rect(x,y,w,h,'#12263d','#39526b')
 if name:body+=icon(name,x+13,y+12)
 if title=='IAM and SSM':
  body+=icon('iam',x+56,y+12)+t(x+104,y+38,title,18)
 else:body+=t(x+(62 if name else 15),y+38,title,19)
 for j,a in enumerate(desc.split('|')):body+=t(x+15,y+71+j*23,a,16,'#c1d3e5',400)
 body+='</g>'
def line(key,c,*pts,dash=False):
 global body
 d='M'+' L'.join('%s %s'%p for p in pts)
 body+=f'<path d="{d}" stroke="{c}" stroke-width="2" fill="none" stroke-linejoin="round" opacity=".78" '+('stroke-dasharray="5 5" ' if dash else '')+f'marker-end="url(#m{c[1:]})"/>'
 if key:paths[key]=[c,pts]
def panel(x,w,name,color):
 global body
 body+=rect(x,116,w,534,'#0c1c2e','#28415a',16)+t(x+(53 if x==294 else 18),150,name,17,color)
 if x==294:body+=icon('vpc',x+17,128,26)
def start(title):
 global body,paths
 paths={}
 body=rect(0,0,1600,900,'#071321',r=0)+f'<image x="28" y="12" width="98" height="81" xlink:href="data:image/png;base64,{logo}"/>'+t(146,46,title,32)+t(147,78,'Awesome IT Support    /    AWS Cloud Infrastructure    /    us-east-1',18,'#a0bacf',400)
 for x,c,a in zip([912,1040,1156,1280,1448],[B,G,O,P,R],['Request','Data','Egress','Operations','Security']):body+=f'<circle cx="{x}" cy="53" r="5" fill="{c}"/>'+t(x+13,59,a,16)
def save(name):
 signature='<text x="1565" y="869" font-size="22" font-weight="700" text-anchor="end" fill="#ffffff" class="portfolio-signature" aria-label="by SRKN"><tspan>by</tspan><tspan dx="5" fill="#f7a22b" font-weight="800">SRKN</tspan></text>'
 svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1600 900" width="1600" height="900" font-family="Arial, sans-serif"><defs>'+''.join(f'<marker id="m{c[1:]}" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="{c}"/></marker>' for c in [B,G,O,P,R])+'</defs>'+body+signature+'</svg>'
 Path('assets/'+name+'.svg').write_text(svg)
 maps.append([svg,paths])
maps=[]
start('AITS — AWS Cloud Architecture')
panel(24,250,'Global edge',B);panel(294,900,'AwesomeITS VPC     /     10.0.0.0/16',G);panel(1214,362,'Regional data services',G)
body+=icon('asg',647,126,29)+t(687,150,'Auto Scaling    2–6 instances    /    Desired 2    /    CPU target 50%',16,O)
a,b,c=174,336,508
box(40,a,218,'Users','Approved IPv4 ranges|HTTPS 443',11,B)
box(40,b,218,'CloudFront','HTTPS only|Caching disabled',0,B)
box(40,c,218,'Global WAF','IPv4 allowlist  ·  Count rules|2,000 requests / IP / 5 min',1,R)
box(312,a,230,'VPC origin','Private connection|HTTP 80 to the ALB',6,B)
box(312,b,230,'Internal ALB','Both private subnets|HTTP 8000  ·  /health',5,B)
box(312,c,230,'Regional WAF','Attached to the ALB|Core rules count only',1,R)
for j,y in enumerate([a,b]):
 box(602,y,260,'EC2  ·  us-east-1'+'ab'[j],f'10.0.{3+j}.0/24  ·  t3.small|Private  ·  Flask / Gunicorn',2,O,id='host'+str(j))
 box(926,y,250,['DynamoDB','S3'][j]+' route','Gateway endpoint|Both private route tables',6,G)
box(1232,a,326,'Amazon DynamoDB','On-demand tickets  ·  PITR|TicketID  /  StatusCreatedIndex',3,G)
box(1232,b,326,'Amazon S3','Private attachments  ·  Versioned|SSE-KMS  ·  S3 Bucket Key',4,G)
box(1232,c,326,'AWS KMS','Shared application key for tickets|and attachments  ·  Auto rotation',10,R)
for j,x in enumerate([602,804]):box(x,c,176,'NAT '+'AB'[j],f'10.0.{j+1}.0/24|Public  ·  EIP '+ 'AB'[j],6,O)
box(1008,c,168,'IGW','Internet gateway|Public routes',0,O)
line('user',B,(149,286),(149,336));line('',R,(149,508),(149,448),dash=True)
line('origin',B,(258,392),(282,392),(282,230),(312,230));line('alb',B,(427,286),(427,336));line('',R,(427,508),(427,448),dash=True)
line('A',B,(542,374),(570,374),(570,230),(602,230));line('B',B,(542,410),(602,410))
for j,y in enumerate([230,392]):
 line('db'[j]+'1',G,(862,y),(926,y));line('db'[j]+'2',G,(1176,y),(1232,y))
line('ad',G,(862,251),(883,251),(883,373),(926,373));line('bd',G,(862,373),(905,373),(905,251),(926,251))
line('na',O,(628,286),(628,311),(587,311),(587,476),(684,476),(684,508))
line('nb',O,(818,448),(818,465),(900,465),(900,508))
line('ia',O,(690,620),(690,635),(1092,635),(1092,620));line('ib',O,(980,564),(1008,564))
line('',R,(1395,508),(1395,448),dash=True);line('',R,(1232,564),(1223,564),(1223,273),(1232,273),dash=True)
body+=t(33,687,'Deployment, access and operations',20,P)
for j,(name,desc,i) in enumerate([('CloudFormation','AwesomeITS stack|Launch template',5),('IAM and SSM','EC2 role  ·  Session Manager|No inbound SSH',8),('Flow Logs','All VPC traffic|Delivery role',6),('CloudWatch','Logs, metrics and alarms|Operations dashboard',7),('SNS','Alert topic|Confirmed email',9),('CloudTrail','Multi-Region audit|S3  ·  Separate KMS key',1)]):
 box(30+j*260,709,234,name,desc,i,P)
line('logs',P,(784,765),(810,765));line('sns',P,(1044,765),(1070,765))
body+=t(34,869,'Traffic simulation',21,B)+t(310,869,'The two private servers share the same ticket table and attachment bucket.',20,'#d7e6f4',400)
save('AITS')
def detail(name,title,rows,foot):
 global body
 start(title)
 for j,(label,color,items) in enumerate(rows):
  y=116+230*j
  body+=rect(24,y,1552,213,'#0c1c2e','#28415a',16)+t(46,y+35,label,20,color)
  for k,(s,desc,i) in enumerate(items):
   x=46+389*k
   box(x,y+54,341,s,desc,i,color,141)
   if k:line(str(j)+str(k),color,(x-48,y+124),(x,y+124))
 body+=t(42,858,foot,20,'#c4ddee',400)
 save(name)
detail('Network','Access and network routes',[
('Inbound request  /  Global edge to private application',B,[
('CloudFront','Approved IPv4 sources only|HTTPS 443  ·  HTTP/2 or HTTP/3|Web responses bypass the cache',0),
('VPC origin','Private connection to origin|CloudFront prefix list restricts|the ALB security group',6),
('Application Load Balancer','Internal  ·  HTTP 80|Regional WAF counts matches|Target checks use /health',5),
('EC2 target group','HTTP 8000 from the ALB only|Private IPv4  ·  No inbound SSH|Flask served by Gunicorn',2)]),
*[(f'Outbound internet access  /  us-east-1{az.lower()}',O,[
('Private subnet '+az,f'10.0.{n+3}.0/24|Amazon Linux 2023|Package and public API requests',2),
('Private route table '+az,'Default IPv4 route|0.0.0.0/0 points to the NAT|gateway in this zone',6),
('NAT gateway '+az,f'Public subnet 10.0.{n+1}.0/24|Elastic IP {az}|Public default route to the IGW',6),
('Internet gateway','Shared VPC attachment|Outbound internet access|Return traffic follows the session',0)]) for n,az in enumerate('AB')]],
'S3 and DynamoDB traffic uses gateway endpoints in both private route tables, bypassing the NAT gateways.')
detail('Data','Ticket and attachment storage',[
('Create a ticket  /  Write the record',G,[('Flask application','Reads the submitted fields|Generates a unique ticket ID|Sets the initial status',2),('Boto3 client','Temporary role credentials|Scoped access through Boto3|IMDSv2 required',10),('DynamoDB endpoint','Private routing to DynamoDB|Available to both servers|HTTPS',6),('Tickets table','PutItem with a unique TicketID|On-demand capacity|Point-in-time recovery enabled',3)]),
('Attach a file  /  Store the object before writing the ticket',G,[('Upload request','Flask limits the whole request|to 5 MiB and sanitizes the name|before creating the object key',2),('S3 endpoint','Both private route tables|Route for regional S3 traffic|HTTPS',6),('Attachments bucket','PutObject  ·  Private and versioned|SSE-KMS with an S3 Bucket Key|Old versions expire after 30 days',4),('Application response','Flask adds the object key and|file name to the ticket before|writing the record to DynamoDB',8)]),
('Find tickets by status  /  Read the newest results first',B,[('Status filter','The user chooses a status|through the web interface',11),('Application query','Boto3 sends a Query request|using the selected status',8),('StatusCreatedIndex','Partition key  ·  TicketStatus|Sort key  ·  CreatedAt|Eventually consistent reads',3),('Ticket list','Up to 50 matching records|sorted by creation time|Newest first',5)])],
'One rotating KMS key protects application data. If the ticket write fails, Flask attempts to delete the uploaded object.')
detail('Operations','Operations and recovery',[
('Instance replacement  /  Desired capacity of two',B,[('Target unavailable','A terminated instance leaves|one healthy target available|for incoming requests',2),('Auto Scaling group','Restores desired capacity|Minimum 2  ·  Maximum 6|CPU scaling target 50%',5),('Launch template','Amazon Linux 2023  ·  t3.small|10 GiB encrypted gp3 root disk|User data installs the app',8),('Target registration','ALB checks /health every 20 s|Timeout 5 s  ·  Thresholds 2 / 3|Healthy targets receive traffic',5)]),
('Operational alerts  /  Metrics to email',P,[('Service metrics','Target health and 5XX errors|DynamoDB write throttles|Detailed EC2 monitoring',7),('CloudWatch alarms','Four operational alarms|Dashboard for investigation|Separate CPU scaling policy',7),('Amazon SNS','Operations topic|Publishes alarm notifications|to subscribed recipients',9),('Email','Confirmed subscription|The operator can investigate|with logs and Session Manager',11)]),
('Audit records  /  Separate encryption and storage',P,[('AWS API activity','Read and write management|events across Regions|Includes global services',8),('CloudTrail','Multi-Region trail|Log file validation enabled|Management events',1),('Log encryption','Dedicated customer KMS key|Automatic key rotation|SSE-KMS for trail files',10),('Audit bucket','Private, versioned S3 storage|Default encryption SSE-S3|Separate from attachments',4)])],
'CloudWatch retains application, bootstrap and VPC flow logs for 14 days. Flow Logs capture all traffic with 60-second aggregation.')
scenes=[
['Web request','CloudFront sends an approved request through the private origin to a healthy server.','user origin alb A B'],
['Create ticket','The application writes the ticket to DynamoDB through its gateway endpoint.','user origin alb A d1 d2'],
['Upload file','Flask stores the attachment in the private S3 bucket through the S3 endpoint.','user origin alb B b1 b2'],
['Save reference','Flask writes the S3 object key and file name to the DynamoDB ticket.','bd d2'],
['Access denied','The global WAF blocks an unlisted IP at CloudFront. No request reaches the ALB.','user'],
['Outbound HTTPS','Each private subnet uses its own NAT gateway for outbound internet access.','na nb ia ib'],
['Instance lost','The load balancer sends new requests to the remaining healthy target in zone B.','user origin alb B'],
['Replacing EC2','Auto Scaling launches a new instance in zone A. Zone B continues serving requests.','user origin alb B'],
['Health restored','The replacement passes health checks and both targets can serve requests again.','user origin alb A B']]
Path('assets/AITS.html').write_text(Path('source/viewer.html').read_text().replace('MAPS_DATA',json.dumps(maps)).replace('SCENES_DATA',json.dumps(scenes)))
for (svg,links),name in zip(maps,['AITS','Network','Data','Operations']):
 packets=''
 for j,(key,(c,pts)) in enumerate(links.items()):
  if key in ('ad','bd'):continue
  d='M'+' L'.join('%s %s'%p for p in pts)
  packets+=f'<g><circle r="10" fill="{c}" opacity=".24"/><circle r="5" fill="{c}" stroke="white"/><animateMotion dur="1.4s" begin="{-1.4+.2*(j%7):.1f}s" repeatCount="indefinite" path="{d}"/></g>'
 Path('assets/'+name+'-animated.svg').write_text(svg.replace('</svg>',packets+'</svg>'))
