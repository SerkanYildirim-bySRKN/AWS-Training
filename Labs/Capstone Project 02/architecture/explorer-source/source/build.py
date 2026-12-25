"""Build the self-contained DocFlow explorer using the Capstone 01 UI shell.
All positions and direct connections are editable below. Policy relationships
are dashed, and never receive animated traffic particles."""
from pathlib import Path
from xml.etree import ElementTree as ET
import base64,json
from content import D,DOCS,DOC_TERMS
ROOT=Path(__file__).resolve().parent.parent
S='http://www.w3.org/2000/svg'; X='http://www.w3.org/1999/xlink'
ET.register_namespace('',S); ET.register_namespace('xlink',X)
Q=lambda s:'{'+S+'}'+s
H='{'+X+'}href'
def elem(parent,tag,attrs=None,txt=None):
    el=ET.SubElement(parent,Q(tag),{k:str(v) for k,v in (attrs or {}).items()})
    if txt is not None: el.text=txt
    return el
def uri(p,mime):
    return f'data:{mime};base64,'+base64.b64encode(p.read_bytes()).decode()
icons={p.stem:uri(p,'image/svg+xml') for p in sorted((ROOT/'assets/icons').glob('*.svg'))}
logo=uri(ROOT/'assets/logo.png','image/png')
# Identical logical canvas and palette to Capstone 01. Orange is workflow,
# rather than egress, which makes sense for the serverless architecture.
W,HGT=1600,735
colors={'request':'var(--request)','data':'var(--data)','workflow':'var(--egress)','ops':'var(--ops)','security':'var(--security)'}
def rect(parent,x,y,w,h,fill,stroke,rx=12,cls=None):
    attrs={'x':x,'y':y,'width':w,'height':h,'rx':rx,'fill':fill,'stroke':stroke}
    if cls: attrs['class']=cls
    return elem(parent,'rect',attrs)
def txt(parent,x,y,s,font=17,fill='var(--text)',weight=400,anchor='start',other=None):
    return elem(parent,'text',{'x':x,'y':y,'font-size':font,'font-weight':weight,'fill':fill,'text-anchor':anchor,**(other or {})},s)

# Each card carries two concise, project-specific configuration lines.
cards={
 'employee':('Employees','Authorized portal users','HTTPS / Cognito JWT'),
 'cognito':('Amazon Cognito','Hosted sign-in · PKCE','Admin-created account'),
 'api':('API Gateway','HTTP API / JWT + IAM','Routes to API Lambda'),
 'apiworker':('API Lambda','Owner checks · presign','300s upload expiration'),
 'ddb':('DynamoDB','Metadata · document state','OwnerCreatedIndex'),
 'cloudfront':('CloudFront','HTTPS edge · OAC','Global distribution'),
 'site':('S3 portal bucket','Private static UI assets','No public S3 website'),
 'input':('S3 input bucket','Versioned incoming/','Clean-tag read policy'),
 'guard':('GuardDuty','Malware Protection for S3','Exact-version result tag'),
 'eb':('EventBridge','Object-created events','GuardDuty event path'),
 'intake':('SQS intake','90s visibility timeout','Maximum 5 receives'),
 'dispatch':('Dispatcher Lambda','Consumes SQS events','Starts state machine'),
 'sfn':('Step Functions','Standard workflow','Wait / branch / retry'),
 'worker':('Worker Lambda','Scan gate · validate','Extract / finalize'),
 'textract':('Amazon Textract','Async text detection','Worker polls job result'),
 'output':('S3 output bucket','Private TXT and JSON','Authorized download'),
 'dlq':('SQS DLQ','Failed intake events','Controlled redrive'),
 'cw':('CloudWatch','Logs · metrics · 4 alarms','7-day application logs'),
 'sns':('SNS alerts','Security / failure emails','Confirmed subscription'),
 'iam':('IAM operator','AWS SigV4 routes','Scoped execution roles'),
 'cfn':('CloudFormation','Single evolving stack','Infrastructure as code')}
# Views share semantic components, but instance IDs are per-view.
# A path is explicitly tied to its source and target, not guessed from geometry.
class View:
    def __init__(self,key,title,rows,groups):
        self.key=key;self.title=title;self.nodes=[];self.edges=[];self.rows=rows;self.groups=groups
        self.over=key=='overview'
        self.xs=[34,348,662,976,1290] if self.over else [34,430,826,1222]
        self.ys=[58,235,412,589] if self.over else [89,310,531]
        self.w=276 if self.over else 344;self.h=98 if self.over else 112
        for r,row in enumerate(rows):
            for c,k in enumerate(row):
                if k:self.nodes.append(dict(id=key+'-'+k,key=k,x=self.xs[c],y=self.ys[r],w=self.w,h=self.h))
    def E(self,a,b,kind,d,label=None,pos=None,policy=False,description=None):
        self.edges.append(dict(id=self.key+'-'+str(len(self.edges)+1),source=self.key+'-'+a,target=self.key+'-'+b,
            type=kind,kind='policy' if policy else 'flow',d=d,label=label,pos=pos,description=description or label or (D[a]['title']+' to '+D[b]['title'])))
        return self
    def make(self):
        s=ET.Element(Q('svg'),{'viewBox':f'0 0 {W} {HGT}','class':'architecture','role':'group','aria-label':self.title,'font-family':'Arial, sans-serif'})
        defs=elem(s,'defs')
        for name,color in colors.items():
            m=elem(defs,'marker',{'id':f'{self.key}-arr-{name}','viewBox':'0 0 10 10','refX':9,'refY':5,'markerWidth':6,'markerHeight':6,'orient':'auto-start-reverse'})
            elem(m,'path',{'d':'M 0 0 L 10 5 L 0 10 z','fill':color})
        for i,(title,color) in enumerate(self.groups):
            gy=(13+177*i) if self.over else (18+221*i)
            rect(s,20,gy,1560,156 if self.over else 190,'var(--group-bg)','var(--group-border)',14,'group-box')
            txt(s,38,gy+26,title,18,colors[color],700)
        for e in self.edges:
            attrs={'d':e['d'],'fill':'none','stroke':colors[e['type']],'stroke-width':'2.1','stroke-linejoin':'round',
             'stroke-linecap':'round','class':'connection'+(' policy' if e['kind']=='policy' else ''),'data-edge':e['id'],
             'data-from':e['source'],'data-to':e['target'],'marker-end':f"url(#{self.key}-arr-{e['type']})"}
            if e['kind']=='policy':attrs['stroke-dasharray']='7 5'
            p=elem(s,'path',attrs);elem(p,'title',txt=e['description'])
        for e in self.edges:
            if e['label']:
                x,y=e['pos']
                txt(s,x,y,e['label'],14,colors[e['type']],600,'middle',{'class':'edge-caption','data-edge-label':e['id']})
        for n in self.nodes:
            k=n['key'];x,y,w,h=(n[k2] for k2 in ['x','y','w','h'])
            g=elem(s,'g',{'class':'component','data-component':k,'data-instance':n['id'],'tabindex':0,'role':'button','aria-label':'Explore '+D[k]['title'],'aria-pressed':'false'})
            rect(g,x,y,w,h,'var(--node-bg)','var(--node-border)',12,'node-box')
            ic=D[k]['icon'];size=42 if self.over else 46
            attrs={'x':x+12,'y':y+10,'width':size,'height':size,H:icons[ic]}
            if ic+'-light' in icons: attrs.update({'data-light-href':icons[ic+'-light'],'data-dark-href':icons[ic]})
            elem(g,'image',attrs)
            title,line1,line2=cards[k]
            txt(g,x+size+21,y+(31 if self.over else 34),title,19 if self.over else 21,weight=700)
            txt(g,x+13,y+(66 if self.over else 76),line1,16 if self.over else 17,'var(--secondary)')
            txt(g,x+13,y+(85 if self.over else 96),line2,16 if self.over else 17,'var(--secondary)')
            elem(g,'title',txt='Explore '+D[k]['title'])
        return dict(svg=ET.tostring(s,encoding='unicode'),nodes=self.nodes,edges=self.edges)
ov=View('overview','DocFlow Enterprise · Final architecture',[
 ['employee','cognito','api','apiworker','ddb'],
 ['cloudfront','site',None,'input','guard'],
 ['worker','sfn','dispatch','intake','dlq'],
 ['textract','output','cfn','cw','sns']],
 [('Employee identity & API','request'),('Static hosting & intake','data'),('Workflow & recovery','workflow'),('Results & operations','ops')])
ov.E('employee','cognito','request','M310 107 H348',description='Employee signs in through Cognito hosted login')
ov.E('employee','api','request','M270 58 V46 H800 V58','JWT API requests',(550,40),description='Employee browser sends the access token to API Gateway')
ov.E('cognito','api','security','M624 107 H662',policy=True,description='API Gateway validates token issuer and audience/scope; not a token transfer from Cognito')
ov.E('api','apiworker','request','M938 107 H976',description='Authorized HTTP API invokes Lambda')
ov.E('apiworker','ddb','data','M1252 107 H1290',description='API creates and queries metadata with ownership checks')
ov.E('employee','cloudfront','request','M245 156 V235',description='Browser fetches HTTPS portal assets')
ov.E('cloudfront','site','data','M310 284 H348',description='CloudFront OAC access to private S3 site')
ov.E('employee','input','data','M281 156 V178 H1152 V235','Direct presigned POST · file bytes',(750,172))
ov.E('input','guard','security','M1252 266 H1290',policy=True,description='Object-created event path via EventBridge triggers malware protection')
ov.E('guard','input','security','M1290 307 H1252',policy=True,description='GuardDuty applies exact-version scan result tag in input S3')
ov.E('input','intake','workflow','M1145 333 V412',description='S3 sends object-created notification directly to SQS intake')
ov.E('worker','input','security','M270 412 V351 H1050 V333','Check exact-version scan tag before read',(650,345),policy=True)
ov.E('intake','dispatch','workflow','M976 461 H938',description='SQS event source mapping invokes Dispatcher Lambda')
ov.E('dispatch','sfn','workflow','M662 461 H624',description='Dispatcher starts state machine')
ov.E('sfn','worker','workflow','M348 461 H310',description='State machine invokes worker tasks for gate, validation, extraction and finalization')
ov.E('intake','dlq','workflow','M1252 461 H1290',description='Repeated intake failure moves message to DLQ')
ov.E('worker','textract','data','M254 510 V589',description='Start and poll asynchronous Textract job for validated clean input')
ov.E('worker','output','data','M282 510 V529 H485 V589','Persist TXT / JSON',(415,523))
ov.E('intake','cw','ops','M1138 510 V589',description='Queue metrics and alarms are evaluated in CloudWatch')
ov.E('cw','sns','ops','M1252 638 H1290',description='CloudWatch alarm state notification to SNS')

pr=View('processing','DocFlow · Document processing',[
 ['employee','input','eb','guard'],
 ['dlq','intake','dispatch','sfn'],
 ['ddb','output','textract','worker']],
 [('Upload and security scan','security'),('Event intake and orchestration','workflow'),('Clean-only extraction and results','data')])
pr.E('employee','input','data','M378 145 H430',description='Direct presigned POST to private input')
pr.E('input','eb','workflow','M774 145 H826',description='S3 object-created event')
pr.E('eb','guard','workflow','M1170 145 H1222',description='GuardDuty-managed object-created event path')
pr.E('guard','input','security','M1425 89 V69 H603 V89','Apply exact-version scan result tag',(1000,83),policy=True)
pr.E('input','intake','workflow','M601 201 V310','S3 notification',(683,256))
pr.E('intake','dlq','workflow','M430 366 H378',description='Receive limit reached before workflow start')
pr.E('intake','dispatch','workflow','M774 366 H826',description='SQS event source mapping invokes dispatcher')
pr.E('dispatch','sfn','workflow','M1170 366 H1222',description='Start Standard execution')
pr.E('sfn','worker','workflow','M1394 422 V531','Scan gate / validate / extract',(1254,478))
pr.E('worker','input','security','M1566 587 H1588 V54 H480 V89','Worker reads exact-version tag',(700,48),policy=True)
pr.E('worker','textract','data','M1222 587 H1170',description='Worker starts and polls asynchronous detection; Textract returns text to worker')
pr.E('worker','output','data','M1420 643 V680 H604 V643','Worker writes extracted text and JSON',(1030,674))
pr.E('worker','ddb','data','M1500 643 V711 H205 V643','Worker persists scan, attempt and terminal status',(850,705))
# Security view: dashed lines are trust/policy relationships, not file bytes.
se=View('security','DocFlow · Identity & security',[
 ['employee','cloudfront','site','cognito'],
 ['iam','api','apiworker','ddb'],
 [None,'output','input','guard']],
 [('Employee access and private portal origin','request'),('Authenticated API & ownership boundary','security'),('Private storage and malware protection','data')])
se.E('employee','cloudfront','request','M378 145 H430',description='HTTPS UI delivery')
se.E('cloudfront','site','data','M774 145 H826',description='OAC-signed S3 origin access')
se.E('employee','cognito','request','M280 89 V69 H1395 V89','Hosted sign-in / PKCE exchange',(860,63))
se.E('employee','api','request','M270 201 V222 H540 V310','Browser bearer token',(410,216))
se.E('cognito','api','security','M1394 201 V235 H660 V310','JWT authorizer trusts Cognito issuer',(985,228),policy=True)
se.E('iam','api','request','M378 366 H430',description='Separate IAM-authorized SigV4 operator routes')
se.E('api','apiworker','request','M774 366 H826',description='Authorized HTTP API invokes backend')
se.E('apiworker','ddb','data','M1170 366 H1222',description='Metadata query and server-side owner comparison')
se.E('apiworker','input','security','M1095 422 V531','Presigns direct upload',(1186,480),policy=True)
se.E('apiworker','output','security','M890 422 V447 H600 V531','Authorizes clean results',(740,441),policy=True)
se.E('input','guard','security','M1170 566 H1222',policy=True,description='Scoped malware scan event path via EventBridge')
se.E('guard','input','security','M1222 608 H1170',policy=True,description='GuardDuty controls result tag; non-clean reads are denied')

op=View('operations','DocFlow · Reliability & operations',[
 ['input','intake','dispatch','sfn'],
 ['cfn','dlq','ddb','worker'],
 ['iam','cw','sns',None]],
 [('Reliable queue intake and orchestration','workflow'),('Deployment, failure state and recovery','ops'),('Operator access, monitoring and notification','ops')])
op.E('input','intake','workflow','M378 145 H430',description='Object-created event')
op.E('intake','dispatch','workflow','M774 145 H826',description='Intake message delivered to dispatcher')
op.E('dispatch','sfn','workflow','M1170 145 H1222',description='Dispatcher starts workflow')
op.E('intake','dlq','workflow','M545 201 V310','5 receives / failure',(450,257))
op.E('dlq','intake','ops','M660 310 V201','Manual redrive after repair',(778,285))
op.E('sfn','worker','workflow','M1395 201 V310','Workflow tasks',(1480,257))
op.E('worker','ddb','data','M1222 366 H1170',description='Persist attempt, failure code, stage and retryability')
op.E('dlq','cw','ops','M600 422 V531','DLQ visible metric',(504,495))
op.E('worker','cw','ops','M1280 422 V436 H700 V531','Lambda logs / metrics',(806,507))
op.E('worker','sns','ops','M1395 422 V448 H998 V531','Application failure / threat alert',(1220,478))
op.E('sfn','cw','ops','M1566 145 H1588 V702 H600 V643','Step Functions failure / timeout metrics',(1040,695))
op.E('cw','sns','ops','M774 587 H826',description='CloudWatch aggregate alarm notification')
# Relationships shown as contextual highlighting and navigable chips, not
# additional physical arrows. Indicate all direct routes via explicit edges.
relations={
 'employee':['cloudfront','cognito','api','input'],
 'cloudfront':['site'],'cognito':['api'],'api':['apiworker','iam'],
 'apiworker':['ddb','input','output','iam'],'ddb':['worker','apiworker'],
 'input':['guard','eb','intake','worker'],'eb':['guard'],
 'guard':['worker','sfn','cw'],'intake':['dispatch','dlq','cw'],
 'dispatch':['sfn','cw'],'sfn':['worker','cw','sns'],
 'worker':['textract','output','ddb','input','guard','cw','sns'],
 'dlq':['iam','cfn','cw'],'cw':['dispatch','sfn','worker','intake','dlq','guard','sns'],
 'cfn':['cloudfront','site','cognito','api','apiworker','ddb','input','guard','eb','intake','dispatch','sfn','worker','output','dlq','cw','sns','iam'],
 'iam':['api','apiworker','worker','dispatch','guard','cfn']}
views={v.key:v.make() for v in (ov,pr,se,op)}
used={n['key'] for v in views.values() for n in v['nodes']}
assert used==set(D),(set(D)-used,used-set(D))
for k,v in D.items(): assert v['icon'] in icons
for v in views.values():
    ids={n['id'] for n in v['nodes']}
    assert all(e['source'] in ids and e['target'] in ids for e in v['edges'])
intro={
 'title':'DocFlow Enterprise','category':'Capstone 02 · Architecture explorer',
 'overview':'AITS employee document workspace built around an authenticated, event-driven, serverless AWS workflow. The explorer describes the final architecture demonstrated in this project, not a live monitoring dashboard.',
 'purpose':'Accept business PDFs and images, screen uploads for malware, extract text from clean valid documents, isolate each employee’s records, and notify operators of failures.',
 'config':[['Region','us-east-1 · global CloudFront'],['Identity','Cognito employees / IAM operators'],['Processing','S3 → SQS → Lambda → Step Functions'],['Security','GuardDuty, exact-version tag gate'],['Results','Textract · private JSON/TXT']],
 'how':['Select any resource to highlight its connected flow and open its explanation.','Select a linked AWS service name to read its official documentation in a new tab. Related component buttons navigate within the explorer.','Switch between Overview, Document Processing, Identity & Security, and Reliability & Operations.','Use Fit, zoom, full screen, or drag to pan when zoomed. Toggle dark/light mode; pause motion during focus.']}
related_labels={key:card[0] for key,card in cards.items()}
assert all(u.startswith('https://docs.aws.amazon.com/') for u in DOCS.values())
payload={'views':views,'components':D,'relationships':relations,'icons':icons,'logo':logo,'intro':intro,'docTerms':DOC_TERMS,'relatedLabels':related_labels}
# The compact file is a human-readable model without repeated embedded SVG art.
(ROOT/'diagram-data.json').write_text(json.dumps({'components':D,'relationships':relations,'views':{k:{'nodes':v['nodes'],'edges':v['edges']} for k,v in views.items()},'intro':intro,'docTerms':DOC_TERMS,'relatedLabels':related_labels},ensure_ascii=False,indent=2)+'\n')
template=(ROOT/'source/template.html').read_text()
css=(ROOT/'source/styles.css').read_text();js=(ROOT/'source/app.js').read_text()
out=template.replace('/*__CSS__*/',css).replace('/*__DATA__*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).replace('/*__JS__*/',js)
# Published entry point remains exactly architecture/index.html.
(ROOT.parent/'index.html').write_text(out)
print('Built',len(used),'component explanations;',sum(len(v['nodes']) for v in views.values()),'interactive instances;',sum(len(v['edges']) for v in views.values()),'diagram connections')
