"""Verify the generated HTML, every component, route and original icon asset."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json,re,hashlib,base64,subprocess
ROOT=Path(__file__).resolve().parent.parent
src=(ROOT/'index.html').read_text()
m=re.search(r'<script>const MODEL=(.*?);</script>',src,re.S)
data=json.loads(m.group(1))
assert set(data['views'])=={'overview','network','data','operations'}
assert len(data['components'])==46
all_ids=set(); keys=set()
for v,model in data['views'].items():
 root=ET.fromstring(model['svg']);ns='{http://www.w3.org/2000/svg}'
 groups=[el for el in root.iter(ns+'g') if el.get('data-component')]
 paths=[el for el in root.iter(ns+'path') if el.get('data-edge') is not None]
 ids={n['id'] for n in model['nodes']}
 assert len(groups)==len(ids)==len(model['nodes'])
 assert len(paths)==len(model['edges'])
 assert not all_ids.intersection(ids);all_ids.update(ids)
 for n in groups:
  assert n.get('role')=='button' and n.get('tabindex')=='0' and n.get('aria-label')
  key=n.get('data-component');keys.add(key)
  assert key in data['components']
 for p,e in zip(paths,model['edges']):
  assert p.get('data-from')==e['source'] and p.get('data-to')==e['target']
  assert e['source'] in ids and e['target'] in ids and e['source']!=e['target']
  assert bool(p.get('stroke-dasharray'))==(e['kind']=='policy')
 for t in root.iter(ns+'text'):assert ' lab' not in (t.text or '').lower()
 print(f'{v}: {len(groups)} interactive resources, {len(paths)} verified paths')
assert keys==set(data['components'])
for k,d in data['components'].items():
 assert set(d)=={'title','category','icon','overview','purpose','config','security','how'}
 assert d['config'] and len(d['how'])>=2 and d['icon'] in data['icons']
 assert ' lab' not in json.dumps(d).lower()
for k,related in data['relationships'].items():
 assert k in keys and set(related)<=keys
# Every embedded AWS icon is a byte-for-byte local file.
for k,value in data['icons'].items():
 exact=(ROOT/'assets/icons'/f'{k}.svg').read_bytes()
 assert base64.b64decode(value.split(',',1)[1])==exact
# Final HTML embeds no external runtime requests.
assert not re.search(r'<(?:script|link)[^>]+(?:src|href)=["\']https?',src,re.I)
assert 'data-theme="dark"' in src and 'id="drawer" aria-hidden="true"' in src
assert 'localStorage' in src
assert '<span class="portfolio-signature" aria-label="by SRKN"><span>by</span><strong>SRKN</strong></span>' in src
assert 'SRKN Branding' not in src
assert src.index('class="portfolio-signature"') > src.index('<footer class="footer">')
# Validate both script blocks with Node syntax checker.
for i,s in enumerate(re.findall(r'<script>(.*?)</script>',src,re.S)):
 p=ROOT/'source'/f'.check-script-{i}.js';p.write_text(s)
 subprocess.run(['node','--check',str(p)],check=True)
 p.unlink()
print('HTML model, all five sections, original local icons and JavaScript syntax verified.')
