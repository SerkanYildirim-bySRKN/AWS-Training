/* Component and focus state unit tests. This lightweight DOM stub tests logic, not browser layout. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(root,'..','index.html'),'utf8');
const model=JSON.parse(html.match(/<script>const MODEL=(.*?);<\/script>/s)[1]);
function elem(tag='div'){
 const c=new Set(),a={},kids=[],events={};let plain='';
 return {
  get textContent(){return plain+kids.map(x=>typeof x==='string'?x:x.textContent).join('')},set textContent(value){plain=String(value);kids.length=0},
  tagName:tag,style:{setProperty(k,v){this[k]=v}},dataset:{},children:kids,attributes:a,
  classList:{add(...x){x.forEach(i=>c.add(i))},remove(...x){x.forEach(i=>c.delete(i))},toggle(k,b){if(b===undefined)b=!c.has(k);b?c.add(k):c.delete(k);return b},contains(k){return c.has(k)}},
  setAttribute(k,v){a[k]=String(v)},getAttribute(k){return a[k]??null},removeAttribute(k){delete a[k]},setAttributeNS(_,k,v){a[k]=String(v)},
  append(...x){kids.push(...x)},appendChild(x){kids.push(x);return x},replaceChildren(...x){plain='';kids.splice(0,kids.length,...x)},
  addEventListener(k,fn){events[k]=fn},fire(k,e={}){events[k]?.(e)},remove(){this.removed=true},focus(){this.focused=true},getBoundingClientRect(){return {left:100,right:200,top:100,bottom:200}},
  clientWidth:1200,clientHeight:620,offsetWidth:1200,offsetHeight:620,scrollLeft:0,scrollTop:0,scrollWidth:1200,scrollHeight:620,
  getTotalLength(){return 100},pauseAnimations(){this.paused=true},unpauseAnimations(){this.paused=false}
 };
}
const els=new Map(),rootEl=elem('html'),meta=elem('meta'),docEvents={};
const tabs=Object.keys(model.views).map(v=>{const x=elem('button');x.dataset.view=v;return x});
const document={
 getElementById(id){if(!els.has(id))els.set(id,elem());return els.get(id)},
 createElement:elem,createElementNS:(_,tag)=>elem(tag),documentElement:rootEl,
 querySelector(sel){if(sel==='meta[name="theme-color"]')return meta;return null},
 querySelectorAll(sel){if(sel==='.tab')return tabs;return []},addEventListener(type,fn){docEvents[type]=fn}
};
const context={MODEL:model,document,window:{innerWidth:1600,matchMedia:()=>({matches:false}),setTimeout:()=>{},addEventListener:()=>{}},console,requestAnimationFrame:fn=>fn(),localStorage:new Map()};
context.localStorage.getItem=k=>context.localStorage.get(k);context.localStorage.setItem=(k,v)=>context.localStorage.set(k,v);
vm.createContext(context);
const script=fs.readFileSync(path.join(__dirname,'app.js'),'utf8');
context.mount=(name)=>{
 const md=model.views[name],nodeElements=md.nodes.map(n=>{let x=elem('g');x.dataset.instance=n.id;x.dataset.component=n.key;return x});
 const edges=md.edges.map(n=>{let x=elem('path');x.dataset.edge=n.id;x.setAttribute('d',n.d);x.setAttribute('stroke','var(--request)');return x});
 const labels=md.edges.filter(n=>n.label).map(n=>{let x=elem('text');x.dataset.edgeLabel=n.id;return x});
 const s=elem('svg');s.querySelector=sel=>sel.includes('data-edge')?edges.find(x=>sel.includes('"'+x.dataset.edge+'"')):nodeElements.find(x=>sel.includes('"'+x.dataset.instance+'"'));
 s.querySelectorAll=sel=>sel==='.component'?nodeElements:sel==='.connection'?edges:sel==='.connection,.edge-caption'?[...edges,...labels]:sel==='.edge-caption'?labels:sel==='.traffic-dot'?s.children.filter(c=>!c.removed):[];
 return s;
};
Object.defineProperty(document.getElementById('diagram'),'innerHTML',{set(value){
 const key=Object.keys(model.views).find(k=>model.views[k].svg===value);
 assert(key,'expected a known view SVG');this.firstElementChild=context.mount(key);
}});
vm.runInContext(script,context);
assert.equal(vm.runInContext('view',context),'overview');
assert.equal(vm.runInContext('drawerOpen',context),false);
assert.equal(rootEl.dataset.theme,'dark');
tabs.find(t=>t.dataset.view==='processing').fire('click');
assert.equal(vm.runInContext('view',context),'processing');
document.getElementById('about').fire('click');
assert.equal(vm.runInContext('drawerOpen',context),true);
docEvents.keydown({key:'Escape',preventDefault(){}});
assert.equal(vm.runInContext('drawerOpen',context),false);
tabs.find(t=>t.dataset.view==='overview').fire('click');
vm.runInContext('selectNode("overview-input");jumpTo("eb")',context);
assert.equal(vm.runInContext('view',context),'processing');
assert.equal(vm.runInContext('selected',context),'processing-eb');
document.getElementById('close-drawer').fire('click');
assert.equal(vm.runInContext('drawerOpen',context),false);
function allNodes(n){return typeof n==='string'?[]:[n,...n.children.flatMap(allNodes)]}
let count=0,linksChecked=0;
for(const [v,state] of Object.entries(model.views)){
 context.currentView=v;vm.runInContext('view=currentView;svg=mount(view)',context);
 for(const n of state.nodes){
  context.testId=n.id;vm.runInContext('selectNode(testId)',context);
  const result=vm.runInContext('({selected,drawerOpen,related:[...neighborSets(selected).relatedInstances],direct:neighborSets(selected).direct,sections:$(\'detail-content\').children.map(x=>x.children[0].textContent),title:$(\'detail-title\').textContent,selectedCount:svg.querySelectorAll(\'.component\').filter(x=>x.classList.contains(\'selected\')).length,activeCount:svg.querySelectorAll(\'.connection\').filter(x=>x.classList.contains(\'active\')).length})',context);
  assert.equal(result.selected,n.id);assert.equal(result.drawerOpen,true);assert.equal(result.title,model.components[n.key].title);
  const d=model.components[n.key],expected=['Overview','Purpose','Configuration','How it works',...(d.security?['Security']:[]),...(vm.runInContext('neighborSets(selected).keys.length',context)?['Related components']:[])];
  assert.deepEqual(Array.from(result.sections),expected);
  const h=document.getElementById('detail-title');
  if(d.docs){assert.equal(h.children[0].tagName,'a');assert.equal(h.children[0].href,d.docs);assert.equal(h.children[0].target,'_blank');assert.equal(h.children[0].rel,'noopener noreferrer');linksChecked++;}
  else {assert.equal(h.children.length,0);assert.equal(n.key,'employee');}
  const parent=document.getElementById('detail-content');
  for(const [label,body] of [['Overview',d.overview],['Purpose',d.purpose],...(d.security?[['Security',d.security]]:[])]){
   const sec=parent.children.find(x=>x.children[0].textContent===label);
   assert.equal(sec.children[1].textContent,body,'linking must preserve prose exactly');
  }
  const how=parent.children.find(x=>x.children[0].textContent==='How it works').children[1];
  assert.deepEqual(how.children.map(x=>x.textContent),d.how);
  for(const a of allNodes(parent).filter(x=>x.tagName==='a')){
   assert(a.href.startsWith('https://docs.aws.amazon.com/'));assert.equal(a.target,'_blank');assert.equal(a.rel,'noopener noreferrer');
   assert(Object.values(model.docTerms).includes(a.href));linksChecked++;
  }
  const relatedSection=parent.children.find(x=>x.children[0].textContent==='Related components');
  if(relatedSection)assert(allNodes(relatedSection).filter(x=>x.tagName==='button').every(x=>x.title.includes('within the architecture')));

  assert.equal(result.selectedCount,1);assert.equal(result.activeCount,result.direct.length);
  assert.equal(vm.runInContext("svg.querySelectorAll('.traffic-dot').length",context),result.direct.filter(e=>e.kind==='flow').length);
  assert.equal(vm.runInContext("svg.querySelectorAll('.edge-caption').filter(x=>x.classList.contains('active')).length",context),result.direct.filter(e=>e.label).length);
  for(const direct of result.direct){const other=direct.source===n.id?direct.target:direct.source;assert(result.related.includes(other));}
  vm.runInContext('closeDrawer(false)',context);
  assert.equal(vm.runInContext('selected===null&&!drawerOpen&&svg.querySelectorAll(".component").every(x=>!x.classList.contains("dim"))',context),true);
  count++;
 }
}
vm.runInContext('applyTheme("light")',context);assert.equal(rootEl.dataset.theme,'light');assert.equal(context.localStorage.getItem('aits-explorer-theme'),'light');
vm.runInContext('applyTheme("dark")',context);assert.equal(rootEl.dataset.theme,'dark');
// Check intro drawer, focus dismissal, zoom, fit calculations and motion state.
vm.runInContext('view="overview";svg=mount(view);openAbout()',context);
assert.equal(vm.runInContext('drawerOpen&&selected===null',context),true);
assert.equal(document.getElementById('drawer-label').textContent,'Project introduction');
assert.equal(document.getElementById('about').getAttribute('aria-expanded'),'true');
assert.equal(document.getElementById('detail-title').textContent,'DocFlow Enterprise');
vm.runInContext('selectNode("overview-employee")',context);
assert.equal(document.getElementById('drawer-label').textContent,'Component focus');
assert.equal(document.getElementById('about').getAttribute('aria-expanded'),'false');
vm.runInContext('motionEnabled=false;updateMotion()',context);
assert.equal(vm.runInContext('svg.paused',context),true);
vm.runInContext('motionEnabled=true;updateMotion()',context);
assert.equal(vm.runInContext('svg.paused',context),false);
vm.runInContext('closeDrawer(false);zoom=1;updateSize()',context);
const width=vm.runInContext('parseFloat(svg.style.width)',context);
vm.runInContext('adjustZoom(.25)',context);
assert(vm.runInContext('parseFloat(svg.style.width)',context)>width);
vm.runInContext('zoom=1;exactFit=true;updateSize()',context);
assert(vm.runInContext('parseFloat(svg.style.width)',context)<=1200-24);
vm.runInContext('openAbout();openAbout()',context);assert.equal(vm.runInContext('drawerOpen',context),false);
// Data-backed cross-view chips: any semantic target exists in at least one view.
const available=new Set(Object.values(model.views).flatMap(v=>v.nodes.map(n=>n.key)));
for(const keys of Object.values(model.relationships))for(const k of keys)assert(available.has(k));
// Longest-match documentation links, no broken token splitting or accidental
// anchors in tag names, and all display text survives linkification.
const sample='AWS Step Functions checks GuardDuty Malware Protection for S3, reads GuardDutyMalwareScanStatus and invokes Worker Lambda. An SQS dead-letter queue preserves failed messages.';
context.sample=sample;
const item=vm.runInContext("richText('p','',sample)",context);
assert.equal(item.textContent,sample);
const anchors=allNodes(item).filter(x=>x.tagName==='a');
assert.deepEqual(anchors.map(a=>a.textContent),['AWS Step Functions','GuardDuty Malware Protection for S3','Worker Lambda','SQS dead-letter queue']);
assert.deepEqual(anchors.map(a=>a.href),anchors.map(a=>model.docTerms[a.textContent]));
assert.equal(allNodes(document.getElementById('detail-title')).filter(x=>x.tagName==='a').length,0,'About title is not a fake AWS service link');
console.log('Passed',count,'component focus/open/close cases and',linksChecked,'generated AWS links; conditional sections, preserved prose, exact aliases, new-tab safety, active routes, themes, About, zoom, navigation and cross-view buttons.');
