"""Sentinel model built with the original AITS explorer framework."""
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


# CARDS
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
        for i,(title,color) in enumerate(self.groups):
            gy=(13+177*i) if self.over else (18+221*i)
            txt(s,38,gy+26,title,18,colors[color],700,other={'paint-order':'stroke','stroke':'var(--group-bg)','stroke-width':'5','stroke-linejoin':'round','class':'group-heading'})
        for n in self.nodes:
            k=n['key'];x,y,w,h=(n[k2] for k2 in ['x','y','w','h'])
            g=elem(s,'g',{'class':'component','data-component':k,'data-instance':n['id'],'tabindex':0,'role':'button','aria-label':'Explore '+D[k]['title'],'aria-pressed':'false'})
            rect(g,x,y,w,h,'var(--node-bg)','var(--node-border)',12,'node-box')
            ic=D[k]['icon'];size=42 if self.over else 46
            attrs={'x':x+12,'y':y+10,'width':size,'height':size,H:icons[ic]}
            if ic+'-light' in icons: attrs.update({'data-light-href':icons[ic+'-light'],'data-dark-href':icons[ic]})
            elem(g,'image',attrs)
            title,line1,line2=cards[k]
            txt(g,x+size+21,y+(31 if self.over else 34),title,18 if self.over else 20,weight=700)
            txt(g,x+13,y+(66 if self.over else 76),line1,16 if self.over else 17,'var(--secondary)')
            txt(g,x+13,y+(85 if self.over else 96),line2,16 if self.over else 17,'var(--secondary)')
            elem(g,'title',txt='Explore '+D[k]['title'])
        return dict(svg=ET.tostring(s,encoding='unicode'),nodes=self.nodes,edges=self.edges)

cards={
'employee':('Employee','Authenticated portal','Finance / IT'),
'admin':('Security admin','Review notifications','Correlate audit events'),
'operator':('AWS activity','Management events','Regional trail'),
'cloudfront':('CloudFront','Existing portal','HTTPS delivery'),
'cognito':('Cognito','User pool identity','Department groups'),
'api':('API Gateway','JWT authorization','Authenticated routes'),
'docapi':('DocFlow Lambda','Content authorization','Protected rendered pages'),
'input':('S3 input','Private document objects','Exact object versions'),
'guard':('GuardDuty','Malware screening','Existing clean-only gate'),
'workflow':('Step Functions','Existing workflow','Clean-only processing'),
'textract':('Textract','Text extraction','Existing DocFlow service'),
'docs':('DynamoDB records','Existing document state','Source and result references'),
'trail':('CloudTrail','Management events','Regional audit trail'),
'auditbucket':('S3 audit','Private audit evidence','Versioned storage'),
'macie':('Macie','Scoped discovery jobs','Custom identifier'),
'results':('S3 discovery results','Detailed object results','Encrypted evidence'),
'kms':('AWS KMS','Customer-managed key','Discovery encryption'),
'eb':('EventBridge','Scoped finding rule','Monitor-only for DocFlow'),
'queue':('SQS','Security finding queue','Asynchronous intake'),
'handler':('Sentinel Lambda','Finding evaluation','Monitor-only branch'),
'registry':('DynamoDB registry','Finding record','Decision context'),
'sync':('Reconciliation','Administrator approved','Exact-version check'),
'class':('DynamoDB class','Classification projection','Matched / no match'),
'policy':('DynamoDB policy','Catalogue and group','View / export rights'),
'sns':('SNS','Security notifications','Authorized subscribers'),
'cw':('CloudWatch','Audit and alert logs','Correlate principal refs'),
'iam':('IAM','Scoped permissions','Service trust boundaries'),
'cfn':('CloudFormation','Infrastructure as code','Separate security stack'),
}
ov=View('overview','Sentinel · Integrated architecture',[
['employee','cloudfront','cognito','api','docapi'],
['input','macie','results','sync','class'],
['eb','queue','handler','registry','sns'],
['trail','auditbucket','cw','policy','admin']],
[('Existing DocFlow portal and identity','request'),('Scoped discovery and verified classification','data'),('Sentinel event monitoring and notification','workflow'),('Audit evidence, access policy and security operations','ops')])
ov.E('employee','cloudfront','request','M310 107 H348',description='Existing HTTPS portal delivery')
ov.E('employee','api','request','M172 156 V175 H1114 V156',description='Browser sends authenticated API requests')
ov.E('employee','cognito','request','M270 58 V46 H800 V58',description='Employee authenticates with Cognito')
ov.E('cognito','api','security','M938 107 H976',policy=True,description='JWT trust boundary')
ov.E('api','docapi','request','M1252 107 H1290',description='Authenticated backend routes')
ov.E('docapi','class','data','M1420 156 V235',description='Read classification before authorizing content')
ov.E('docapi','policy','security','M1520 156 V183 H1270 V638 H1252',policy=True,description='Evaluate explicit per-document access policy')
ov.E('input','macie','data','M310 284 H348',description='Approved object discovery scope')
ov.E('macie','results','data','M624 284 H662',description='Detailed discovery results')
ov.E('results','sync','data','M938 284 H976',description='Read completed exact-version result')
ov.E('sync','class','data','M1252 284 H1290',description='Explicit classification projection')
ov.E('macie','eb','workflow','M485 333 V357 H24 V461 H34',description='Genuine sensitive-data findings')
ov.E('eb','queue','workflow','M310 461 H348')
ov.E('queue','handler','workflow','M624 461 H662')
ov.E('handler','registry','data','M938 461 H976')
ov.E('handler','sns','ops','M820 510 V536 H1490 V510',description='Scoped operator notice')
ov.E('docapi','sns','ops','M1566 116 H1589 V461 H1566',description='Confidential activity notification')
ov.E('handler','cw','ops','M800 510 V589',description='Security event logs')
ov.E('sns','admin','ops','M1428 510 V589')
ov.E('trail','auditbucket','data','M310 638 H348')
au=View('audit','Sentinel · Cloud activity audit',[
['operator','cfn','trail',None],
[None,'iam','auditbucket',None],
[None,None,'admin',None]],
[('Regional AWS management activity and audit infrastructure','request'),('Private retained audit evidence','security'),('Security review','ops')])
au.E('operator','trail','data','M258 89 V69 H998 V89','Management events',(640,61))
au.E('cfn','trail','security','M774 145 H826',policy=True)
au.E('trail','auditbucket','data','M998 201 V310','Log delivery',(1095,258))
au.E('iam','auditbucket','security','M774 366 H826',policy=True)
au.E('auditbucket','admin','ops','M998 422 V531','Authorized investigation',(1133,477))
di=View('discovery','Sentinel · Sensitive-data discovery',[
['input','macie','results','kms'],
['eb','queue','handler','registry'],
[None,None,'cw','sns']],
[('Selected objects and encrypted discovery evidence','data'),('Genuine finding event pipeline','workflow'),('Operational visibility','ops')])
di.E('input','macie','data','M378 145 H430')
di.E('macie','results','data','M774 145 H826')
di.E('kms','results','security','M1222 145 H1170',policy=True)
di.E('macie','eb','workflow','M602 201 V229 H350 V310','Scoped finding',(475,222))
di.E('eb','queue','workflow','M378 366 H430')
di.E('queue','handler','workflow','M774 366 H826')
di.E('handler','registry','data','M1170 366 H1222')
di.E('handler','cw','ops','M998 422 V531','Decision logs',(921,479))
di.E('handler','sns','ops','M1090 422 V464 H1394 V531','Security notice',(1238,456))
it=View('integration','Sentinel · DocFlow integration',[
['input','guard','workflow','textract'],
['macie','results','sync','docs'],
['class','policy','docapi','api']],
[('Existing clean-only document processing','workflow'),('Independent discovery and approved reconciliation','data'),('Classification, policy and portal enforcement','security')])
it.E('input','guard','workflow','M378 145 H430',description='Existing scoped scan event path')
it.E('guard','workflow','security','M774 145 H826',policy=True,description='Workflow checks exact-version clean scan tag')
it.E('workflow','textract','workflow','M1170 145 H1222',description='Worker tasks invoke asynchronous extraction')
it.E('textract','docs','data','M1394 201 V310','Worker stores results and state',(1230,222))
it.E('input','macie','data','M350 201 V310','Independent discovery',(450,222))
it.E('macie','results','data','M378 366 H430')
it.E('results','sync','data','M774 366 H826')
it.E('docs','sync','data','M1222 366 H1170',description='Verify document version')
it.E('sync','class','data','M998 422 V449 H350 V531','Verified projection',(650,441))
it.E('class','docapi','data','M206 643 V686 H998 V643','Classification lookup',(601,679))
it.E('policy','docapi','security','M774 587 H826',policy=True)
it.E('api','docapi','request','M1222 587 H1170')
ac=View('access','Sentinel · Identity and access governance',[
['employee','cloudfront','cognito','api'],
['class','policy','docapi','input'],
['docs',None,'cw','sns']],
[('Employee authentication and authenticated requests','request'),('Server-side document access boundary','security'),('Existing document state and security telemetry','ops')])
ac.E('employee','cloudfront','request','M378 145 H430')
ac.E('employee','api','request','M270 201 V222 H1460 V201',description='Browser sends authenticated API requests')
ac.E('employee','cognito','request','M258 89 V69 H998 V89','Sign-in / group claims',(650,61))
ac.E('cognito','api','security','M1170 145 H1222',policy=True)
ac.E('api','docapi','request','M1394 201 V256 H998 V310','Authenticated API request',(1196,249))
ac.E('class','docapi','data','M206 422 V449 H930 V422','Classification lookup',(576,441))
ac.E('policy','docapi','security','M774 366 H826',policy=True)
ac.E('docapi','input','security','M1170 366 H1222',policy=True,description='Authorized exact-version read; no source URL for confidential content')
ac.E('docs','docapi','data','M350 531 V509 H878 V422','Document reference',(610,502))
ac.E('docapi','cw','ops','M998 422 V531','Access decision logs',(1090,505))
ac.E('docapi','sns','ops','M1094 422 V470 H1394 V531','Confidential activity alert',(1250,462))
mo=View('monitoring','Sentinel · Confidential activity monitoring',[
['employee','cognito','api','docapi'],
['class','policy','cw','sns'],
[None,'admin',None,None]],
[('Authenticated document activity','request'),('Authorization context, audit records and alerts','ops'),('Security administrator review','ops')])
mo.E('employee','api','request','M270 201 V216 H1080 V201',description='Authenticated browser request')
mo.E('employee','cognito','request','M378 145 H430')
mo.E('cognito','api','security','M774 145 H826',policy=True)
mo.E('api','docapi','request','M1170 145 H1222')
mo.E('class','docapi','data','M206 310 V236 H1300 V201','Known confidential classification',(740,228))
mo.E('policy','docapi','security','M602 310 V268 H1350 V201','Viewer and export policy',(980,260),policy=True)
mo.E('docapi','cw','ops','M1400 201 V289 H998 V310','Pseudonymous logs',(1082,283))
mo.E('docapi','sns','ops','M1490 201 V310','Identified alert',(1440,250))
mo.E('cw','admin','ops','M998 422 V480 H682 V531','Correlate events',(850,473))
mo.E('sns','admin','ops','M1394 422 V506 H602 V531','Authorized email delivery',(1060,499))
relations={'employee':['cloudfront','cognito','api'],'cloudfront':['api'],'cognito':['policy','api'],'api':['docapi'],'docapi':['input','docs','class','policy','cw','sns'],'trail':['auditbucket','iam','cfn'],'macie':['input','kms','results','eb'],'eb':['queue'],'queue':['handler'],'handler':['registry','cw','sns'],'sync':['results','docs','class'],'workflow':['input','guard','textract','docs'],'iam':['cfn','auditbucket','kms','handler','docapi'],'sns':['admin'],'cw':['admin']}
views={v.key:v.make() for v in (ov,au,di,it,ac,mo)}
used={n['key'] for v in views.values() for n in v['nodes']}
assert used==set(D),(set(D)-used,used-set(D))
intro={'title':'Sentinel Cloud Security','category':'Capstone 03 · Architecture explorer',
'overview':'AITS Sentinel adds management-event audit, targeted sensitive-data discovery, document access governance and confidential-activity monitoring to the existing DocFlow platform. This is the final demonstrated architecture, not a live console.',
'purpose':'Make classified documents discoverable without exposing their contents to unauthorized employees, preserve legitimate business use and identify confidential access requests.',
'config':[['Audit','CloudTrail · private S3'],['Discovery','Macie · KMS-encrypted detailed results'],['Governance','Cognito groups · explicit DynamoDB policy'],['Monitoring','CloudWatch · SNS administrator notices']],
'how':['Select a resource to highlight its connected flow and open the explanation.','Official AWS resource names link to documentation. Related component buttons navigate within this explorer.','Switch between Overview, Audit, Data Discovery, DocFlow Integration, Identity & Access, and Monitoring.','Use Fit, zoom, fullscreen or drag to pan when zoomed. Toggle dark/light mode and pause motion during focus.']}
related_labels={key:card[0] for key,card in cards.items()}
payload={'views':views,'components':D,'relationships':relations,'icons':icons,'logo':logo,'intro':intro,'docTerms':DOC_TERMS,'relatedLabels':related_labels}
(ROOT/'diagram-data.json').write_text(json.dumps({'components':D,'relationships':relations,'views':{k:{'nodes':v['nodes'],'edges':v['edges']} for k,v in views.items()},'intro':intro,'docTerms':DOC_TERMS,'relatedLabels':related_labels},ensure_ascii=False,indent=2)+'\n')
template=(ROOT/'source/template.html').read_text()
css=(ROOT/'source/styles.css').read_text();js=(ROOT/'source/app.js').read_text()
out=template.replace('/*__CSS__*/',css).replace('/*__DATA__*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).replace('/*__JS__*/',js)
(ROOT.parent/'index.html').write_text(out)
print('Built',len(used),'component explanations;',sum(len(v['nodes']) for v in views.values()),'interactive instances;',sum(len(v['edges']) for v in views.values()),'diagram connections')
