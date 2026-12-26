"""Export static visualizations from the exact interactive model."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re,json,subprocess
from build import ROOT,views,logo,Q,H,elem,txt,rect
out=ROOT.parent/'diagrams';out.mkdir(exist_ok=True)
palette=dict(re.findall(r'--([\w-]+):([^;}]+)',(ROOT/'source/styles.css').read_text().split('\n')[0]))
titles={'overview':'Final integrated architecture','audit':'Cloud activity audit','discovery':'Sensitive-data discovery','integration':'DocFlow integration','access':'Identity and access governance','monitoring':'Confidential activity monitoring'}
def render(k,v):
    svg=ET.Element(Q('svg'),{'viewBox':'0 0 1600 875','width':'1600','height':'875','font-family':'Arial,sans-serif'})
    rect(svg,0,0,1600,875,'var(--canvas)','none',0)
    rect(svg,0,0,1600,96,'var(--header)','none',0)
    elem(svg,'image',{'x':26,'y':10,'width':76,'height':76,H:logo})
    txt(svg,120,40,'AITS Sentinel Cloud Security',30,weight=700)
    txt(svg,120,69,titles[k],21,'var(--muted)')
    txt(svg,1570,42,'Capstone 03',19,'var(--accent)',700,'end')
    g=elem(svg,'g',{'transform':'translate(0 98)'})
    for child in ET.fromstring(v['svg']):g.append(child)
    for t in g.iter(Q('text')):
        if t.get('class')=='edge-caption':
            t.set('stroke','var(--canvas)');t.set('stroke-width','4');t.set('paint-order','stroke')
    x=32
    for label,c,dash in [('Request','request',False),('Data','data',False),('Workflow','egress',False),('Operations','ops',False),('Security','security',True)]:
        a={'x1':x,'x2':x+28,'y1':849,'y2':849,'stroke':f'var(--{c})','stroke-width':3}
        if dash:a['stroke-dasharray']='7 4'
        elem(svg,'line',a);txt(svg,x+38,855,label,16,'var(--muted)');x+=156
    txt(svg,1495,855,'by',18,'var(--brand-by)',700,'end')
    txt(svg,1502,855,'SRKN',18,'var(--brand-orange)',700)
    content=ET.tostring(svg,encoding='unicode')
    content=re.sub(r'var\(--([\w-]+)\)',lambda m:palette[m[1]],content)
    (out/f'{k}.svg').write_text(content)
    subprocess.run(['inkscape',str(out/f'{k}.svg'),'--export-filename='+str(out/f'{k}.png')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for k,v in views.items():render(k,v)
print('Rendered',len(views),'static views.')
