"""Static audit: model, SVG node/edge geometry, icon bytes and JS syntax."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json,re,hashlib,base64,subprocess
ROOT=Path(__file__).resolve().parent.parent
html=(ROOT.parent/'index.html').read_text()
m=re.search(r'<script>const MODEL=(.*?);</script>',html,re.S);data=json.loads(m.group(1))
assert set(data['views'])=={'overview','audit','discovery','integration','access','monitoring'}
assert len(data['components'])>=16
keys=set();all_ids=set()
def points(d):
    # All routes use M/H/V, so endpoint and interior geometry can be checked exactly.
    t=re.findall(r'[MHV]|-?\d+(?:\.\d+)?',d)
    assert t[0]=='M'
    p=[(float(t[1]),float(t[2]))]
    for cmd,num in zip(t[3::2],t[4::2]):
        x,y=p[-1];v=float(num)
        assert cmd in ('H','V')
        p.append((v,y) if cmd=='H' else (x,v))
    return p
def boundary(p,n):
    x,y=p;a,b,w,h=[n[k] for k in ('x','y','w','h')]
    return (a<=x<=a+w and y in (b,b+h)) or (b<=y<=b+h and x in (a,a+w))
def intersects(a,b,n):
    x,y=a;u,v=b;left,top,w,h=[n[k] for k in ('x','y','w','h')]
    right,bottom=left+w,top+h
    if x==u:return left<x<right and max(min(y,v),top)<min(max(y,v),bottom)
    if y==v:return top<y<bottom and max(min(x,u),left)<min(max(x,u),right)
    raise AssertionError('Non-orthogonal route')
for key,v in data['views'].items():
    s=ET.fromstring(v['svg']);ns='{http://www.w3.org/2000/svg}'
    assert s.attrib['viewBox']=='0 0 1600 735'
    nodes={n['id']:n for n in v['nodes']};groups=[g for g in s.iter(ns+'g') if g.get('data-component')]
    routes=[p for p in s.iter(ns+'path') if p.get('data-edge')]
    assert len(nodes)==len(v['nodes'])==len(groups)
    assert len(routes)==len(v['edges'])
    assert not all_ids.intersection(nodes);all_ids.update(nodes)
    for g in groups:
        n=nodes[g.get('data-instance')];k=n['key'];keys.add(k)
        assert g.get('data-component')==k and g.get('role')=='button' and g.get('tabindex')=='0'
        assert g.get('aria-label') and g.find(ns+'image') is not None
        assert 0<=n['x']<n['x']+n['w']<=1600 and 0<=n['y']<n['y']+n['h']<=735
    for route,e in zip(routes,v['edges']):
        assert route.get('data-from')==e['source'] and route.get('data-to')==e['target']
        assert bool(route.get('stroke-dasharray'))==(e['kind']=='policy')
        assert route.get('d')==e['d']
        pts=points(e['d'])
        assert boundary(pts[0],nodes[e['source']]),e
        assert boundary(pts[-1],nodes[e['target']]),e
        assert all(0<=x<=1600 and 0<=y<=735 for x,y in pts)
        for a,b in zip(pts,pts[1:]):
            for n in nodes.values():assert not intersects(a,b,n),(key,e['id'],n['key'],a,b)
    print(f'{key}: {len(nodes)} interactive cards / {len(routes)} route endpoints and segments validated')
assert keys==set(data['components'])
for k,d in data['components'].items():
    assert set(d)=={'title','category','icon','docs','overview','purpose','config','security','how'}
    assert len(d['overview'].split())>=10
    assert (d['docs'] is None)==(k in ('employee','admin','operator','sync'))
    if d['docs']:assert d['docs'].startswith('https://docs.aws.amazon.com/') and d['docs'] in data['docTerms'].values()
    assert d['config'] and len(d['how'])>=2 and d['icon'] in data['icons']
assert len(set(data['docTerms'].values()))>=12
assert all(u.startswith('https://docs.aws.amazon.com/') for u in data['docTerms'].values())
assert set(data['relatedLabels'])==keys
assert 'Observed validation' not in html and 'Failure handling' not in html
for k,rs in data['relationships'].items():assert k in keys and set(rs)<=keys
manifest=json.loads((ROOT/'assets/icons/manifest.json').read_text())
for key,uri in data['icons'].items():
    original=(ROOT/'assets/icons'/f'{key}.svg').read_bytes()
    assert base64.b64decode(uri.split(',',1)[1])==original
    assert manifest[key+'.svg']['sha256']==hashlib.sha256(original).hexdigest()
assert base64.b64decode(data['logo'].split(',',1)[1])==(ROOT/'assets/logo.png').read_bytes()
assert not re.search(r'<(?:script|link)[^>]+(?:src|href)=["\']https?',html,re.I)
assert 'data-theme="dark"' in html and 'aria-hidden="true"' in html
assert '<span class="portfolio-signature" aria-label="by SRKN"><span>by</span><strong>SRKN</strong></span>' in html
for script in re.findall(r'<script>(.*?)</script>',html,re.S):
    subprocess.run(['node','--check','-'],input=script,text=True,check=True)
print('Component data, routing geometry, local icons, theme/branding markup and script syntax passed.')
