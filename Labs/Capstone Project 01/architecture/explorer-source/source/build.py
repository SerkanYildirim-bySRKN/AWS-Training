"""Build an offline, self-contained AITS architecture portfolio explorer."""
from pathlib import Path
from xml.etree import ElementTree as ET
import base64,copy,json,re
from content import D
ROOT=Path(__file__).resolve().parent.parent
S='http://www.w3.org/2000/svg'; X='http://www.w3.org/1999/xlink'
ET.register_namespace('',S); ET.register_namespace('xlink',X)
Q=lambda s:'{'+S+'}'+s
H='{'+X+'}href'
def el(parent,tag,**attrs):return ET.SubElement(parent,Q(tag),{k.replace('_','-'):str(v) for k,v in attrs.items()})
def data(p):return 'data:image/svg+xml;base64,'+base64.b64encode(p.read_bytes()).decode()
icon_data={}
for p in (ROOT/'assets/icons').glob('*.svg'):icon_data[p.stem]=data(p)
logo='data:image/png;base64,'+base64.b64encode((ROOT/'assets/logo.png').read_bytes()).decode()
light_map={icon_data[k]:icon_data[k+'-light'] for k in ['users','code','document']}
palette={'#071321':'--canvas','#0c1c2e':'--group-bg','#28415a':'--group-border','#12263d':'--node-bg','#39526b':'--node-border',
 '#f3f8ff':'--text','#a0bacf':'--muted','#c1d3e5':'--secondary','#65cdff':'--request','#51e4b4':'--data','#ffb453':'--egress','#cd9afa':'--ops','#ff778a':'--security'}
overview={
 'Users':'users','CloudFront':'cloudfront','Global WAF':'global-waf','VPC origin':'origin','Internal ALB':'alb','Regional WAF':'regional-waf',
 'EC2  ·  us-east-1a':'ec2-a','EC2  ·  us-east-1b':'ec2-b','DynamoDB route':'dynamo-endpoint','S3 route':'s3-endpoint',
 'Amazon DynamoDB':'dynamodb','Amazon S3':'s3','AWS KMS':'kms','NAT A':'nat-a','NAT B':'nat-b','IGW':'igw','CloudFormation':'cfn',
 'IAM and SSM':'iam-ssm','Flow Logs':'flow','CloudWatch':'cloudwatch','SNS':'sns','CloudTrail':'trail'}
rows={
 'network':[['cloudfront','origin','alb','target-group'],['subnet-a','route-a','nat-a','igw'],['subnet-b','route-b','nat-b','igw']],
 'data':[['flask','boto3','dynamo-endpoint','dynamodb'],['upload','s3-endpoint','s3','response'],['status-filter','query','gsi','ticket-list']],
 'operations':[['unavailable','asg','launch','registration'],['metrics','alarms','sns','email'],['api-activity','trail','audit-key','audit-bucket']]}
edges_ov=[
 ('users','cloudfront'),('global-waf','cloudfront'),('cloudfront','origin'),('origin','alb'),('regional-waf','alb'),
 ('alb','ec2-a'),('alb','ec2-b'),('ec2-a','dynamo-endpoint'),('dynamo-endpoint','dynamodb'),('ec2-b','s3-endpoint'),('s3-endpoint','s3'),
 ('ec2-a','s3-endpoint'),('ec2-b','dynamo-endpoint'),('ec2-a','nat-a'),('ec2-b','nat-b'),('nat-a','igw'),('nat-b','igw'),
 ('kms','s3'),('kms','dynamodb'),('flow','cloudwatch'),('cloudwatch','sns')]
semantic={
 'vpc':['alb','origin','ec2-a','ec2-b','dynamo-endpoint','s3-endpoint','nat-a','nat-b','igw','flow','asg'],
 'asg':['ec2-a','ec2-b','alb','launch','registration','cfn','cloudwatch'],
 'cfn':['vpc','asg','cloudfront','origin','alb','dynamodb','s3','kms','global-waf','regional-waf','trail','cloudwatch','iam-ssm'],
 'iam-ssm':['ec2-a','ec2-b','dynamodb','s3','kms','boto3'],
 'cloudwatch':['alb','ec2-a','ec2-b','dynamodb','flow','sns','metrics','alarms'],
 'trail':['api-activity','audit-key','audit-bucket'],
 'global-waf':['users','cloudfront'],'regional-waf':['alb'],
 'flask':['ec2-a','ec2-b','boto3','dynamodb','s3'],'dynamodb':['gsi','query','kms'],
 's3':['upload','response','kms'],'target-group':['alb','ec2-a','ec2-b','registration'],
 'sns':['alarms','email'],'registration':['asg','launch','target-group'],'unavailable':['asg','registration'],
 'route-a':['subnet-a','nat-a','dynamo-endpoint','s3-endpoint'],'route-b':['subnet-b','nat-b','dynamo-endpoint','s3-endpoint']}
# Semantic links are shown as related components, not invented packet paths.
def transform(view,filename):
 old=ET.parse(ROOT/'assets/diagrams'/filename).getroot(); src=list(old)
 r=ET.Element(Q('svg'),{'viewBox':'0 106 1600 735','class':'architecture','aria-label':view.title()+' architecture','role':'group','font-family':'Arial, sans-serif'})
 r.append(copy.deepcopy(src[0]))
 start=next(i for i,e in enumerate(src) if e.tag==Q('rect') and e.get('x')=='24' and e.get('y')=='116')
 end=len(src)-(2 if view=='overview' else 1)
 content=[copy.deepcopy(e) for e in src[start:end]]
 # Preserve existing network geometry, but make VPC/asg headers operable.
 if view=='overview':
  def header(parent,idxs,cid,x,y,w,h):
   g=ET.Element(Q('g'),{'class':'component header-component','data-component':cid,'data-instance':view+'-'+cid,'tabindex':'0','role':'button','aria-label':'Explore '+D[cid]['title']})
   el(g,'rect',x=x,y=y,width=w,height=h,rx=7,fill='transparent',stroke='transparent',class_='header-hit')
   g[0].attrib.pop('class-',None);g[0].set('class','header-hit')
   for idx in idxs:g.append(content[idx])
   g.append(ET.Element(Q('title')));g[-1].text='Explore '+D[cid]['title']
   return g
  # elements: global rect/title, vpc rect/title/icon, regional rect/title, ASG icon/title
  content=[*content[:3],header(None,[3,4],'vpc',301,120,324,40),*content[5:7],header(None,[7,8],'asg',639,120,540,40),*content[9:]]
 nodes=[]; oldid={}
 for e in content:
  if e.tag==Q('g') and not e.get('data-component'):
   txt=e.find(Q('text')).text
   if view=='overview':cid=overview[txt]
   else:
    rect=e.find(Q('rect'));j=(int(rect.get('y'))-170)//230
    k=(int(rect.get('x'))-46)//389
    cid=rows[view][j][k]
   instance=view+'-'+str(len(nodes))+'-'+cid;oldid[e.get('id')]=instance
   e.attrib.pop('id',None);e.attrib.update({'class':'component','data-component':cid,'data-instance':instance,'tabindex':'0','role':'button','aria-label':'Explore '+D[cid]['title']})
   e.find(Q('rect')).set('class','node-box')
   t=el(e,'title');t.text='Explore '+D[cid]['title']
   nodes.append((instance,cid,e))
  elif e.tag==Q('g') and e.get('data-component'):
   nodes.append((e.get('data-instance'),e.get('data-component'),e))
  elif e.tag==Q('rect'):
   e.set('class','group-box')
 # Use exact unique instance keys, including repeated internet gateways.
 connections=[e for e in content if e.tag==Q('path')]
 if view=='overview':
  assert len(connections)==len(edges_ov)
  by={key:instance for instance,key,_ in nodes}
  edge_pairs=[(by[a],by[b]) for a,b in edges_ov]
 else:
  byxy={(int(n.find(Q('rect')).get('x')),int(n.find(Q('rect')).get('y'))):instance for instance,_,n in nodes}
  edge_pairs=[]
  for j in range(3):
   for k in range(1,4):
    y=170+230*j
    edge_pairs.append((byxy[(46+389*(k-1),y)],byxy[(46+389*k,y)]))
  assert len(connections)==len(edge_pairs)
 edges=[]
 for i,(e,(a,b)) in enumerate(zip(connections,edge_pairs)):
  attr={'class':'connection'+(' policy' if e.get('stroke-dasharray') else ''),'data-edge':str(i),'data-from':a,'data-to':b}
  e.attrib.update(attr)
  edges.append(dict(id=str(i),source=a,target=b,kind='policy' if e.get('stroke-dasharray') else 'flow'))
 for node in content:r.append(node)
 for node in r.iter():
  for key,val in list(node.attrib.items()):
   if key in ('fill','stroke') and val in palette:node.set(key,'var('+palette[val]+')')
   if key==H and val in light_map:node.set('data-light-href',light_map[val]);node.set('data-dark-href',val)
 # Ensure all visible content is backed by the five sections.
 return dict(svg=ET.tostring(r,encoding='unicode'),nodes=[dict(id=a,key=b) for a,b,_ in nodes],edges=edges)
views={k:transform(k,f+'.svg') for k,f in [('overview','AITS'),('network','Network'),('data','Data'),('operations','Operations')]}
used={n['key'] for v in views.values() for n in v['nodes']}
assert used==set(D),(set(D)-used,used-set(D))
for k,v in D.items():assert v['icon'] in icon_data
payload={'views':views,'components':D,'relationships':semantic,'icons':icon_data,'logo':logo}
template=(ROOT/'source/template.html').read_text()
css=(ROOT/'source/styles.css').read_text(); js=(ROOT/'source/app.js').read_text()
out=template.replace('/*__CSS__*/',css).replace('/*__DATA__*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).replace('/*__JS__*/',js)
(ROOT/'index.html').write_text(out)
(ROOT/'delivery').mkdir(exist_ok=True)
(ROOT/'delivery/AITS-Architecture-Explorer.html').write_text(out)
(ROOT/'source/components.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
print('Built',len(used),'component explanations;',sum(len(v['nodes']) for v in views.values()),'interactive component instances;',sum(len(v['edges']) for v in views.values()),'diagram connections')
