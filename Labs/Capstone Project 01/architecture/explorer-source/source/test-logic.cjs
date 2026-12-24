/* Component and focus state unit tests. This lightweight DOM stub tests logic, not browser layout. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const model=JSON.parse(html.match(/<script>const MODEL=(.*?);<\/script>/s)[1]);
function elem(tag='div'){
 const c=new Set(),a={},kids=[];
 return {
  tagName:tag,style:{setProperty(k,v){this[k]=v}},dataset:{},children:kids,attributes:a,
  classList:{add(...x){x.forEach(i=>c.add(i))},remove(...x){x.forEach(i=>c.delete(i))},toggle(k,b){if(b===undefined)b=!c.has(k);b?c.add(k):c.delete(k);return b},contains(k){return c.has(k)}},
  setAttribute(k,v){a[k]=String(v)},getAttribute(k){return a[k]??null},removeAttribute(k){delete a[k]},setAttributeNS(_,k,v){a[k]=String(v)},
  append(...x){kids.push(...x)},appendChild(x){kids.push(x);return x},replaceChildren(...x){kids.splice(0,kids.length,...x)},
  addEventListener(){},remove(){this.removed=true},focus(){},getBoundingClientRect(){return {left:100,right:200,top:100,bottom:200}},
  clientWidth:1200,clientHeight:620,offsetWidth:1200,offsetHeight:620,scrollLeft:0,scrollTop:0,scrollWidth:1200,scrollHeight:620,
  getTotalLength(){return 100},pauseAnimations(){this.paused=true},unpauseAnimations(){this.paused=false}
 };
}
const els=new Map(),rootEl=elem('html'),meta=elem('meta');
const tabs=Object.keys(model.views).map(v=>{const x=elem('button');x.dataset.view=v;return x});
const document={
 getElementById(id){if(!els.has(id))els.set(id,elem());return els.get(id)},
 createElement:elem,createElementNS:(_,tag)=>elem(tag),documentElement:rootEl,
 querySelector(sel){if(sel==='meta[name="theme-color"]')return meta;return null},
 querySelectorAll(sel){if(sel==='.tab')return tabs;return []},addEventListener(){}
};
const context={MODEL:model,document,window:{innerWidth:1600,matchMedia:()=>({matches:false}),setTimeout:()=>{},addEventListener:()=>{}},console,requestAnimationFrame:fn=>fn(),localStorage:new Map()};
context.localStorage.getItem=k=>context.localStorage.get(k);context.localStorage.setItem=(k,v)=>context.localStorage.set(k,v);
vm.createContext(context);
const script=fs.readFileSync(path.join(__dirname,'app.js'),'utf8');
vm.runInContext(script.split("$('theme-toggle').addEventListener")[0],context);
context.mount=(name)=>{
 const md=model.views[name],nodeElements=md.nodes.map(n=>{let x=elem('g');x.dataset.instance=n.id;x.dataset.component=n.key;return x});
 const edges=md.edges.map(n=>{let x=elem('path');x.dataset.edge=n.id;x.setAttribute('d','M0 0L100 0');x.setAttribute('stroke','var(--request)');return x});
 const s=elem('svg');s.querySelector=sel=>sel.includes('data-edge')?edges.find(x=>sel.includes('"'+x.dataset.edge+'"')):nodeElements.find(x=>sel.includes('"'+x.dataset.instance+'"'));
 s.querySelectorAll=sel=>sel==='.component'?nodeElements:sel==='.connection'?edges:sel==='.traffic-dot'?s.children.filter(c=>!c.removed):[];
 return s;
};
let count=0;
for(const [v,state] of Object.entries(model.views)){
 context.currentView=v;vm.runInContext('view=currentView;svg=mount(view)',context);
 for(const n of state.nodes){
  context.testId=n.id;vm.runInContext('selectNode(testId)',context);
  const result=vm.runInContext('({selected,drawerOpen,related:[...neighborSets(selected).relatedInstances],direct:neighborSets(selected).direct,sections:$(\'detail-content\').children.map(x=>x.children[0].textContent),title:$(\'detail-title\').textContent,selectedCount:svg.querySelectorAll(\'.component\').filter(x=>x.classList.contains(\'selected\')).length,activeCount:svg.querySelectorAll(\'.connection\').filter(x=>x.classList.contains(\'active\')).length})',context);
  assert.equal(result.selected,n.id);assert.equal(result.drawerOpen,true);assert.equal(result.title,model.components[n.key].title);
  assert.deepEqual(Array.from(result.sections),['Overview','Purpose','Configuration','Security','How it works']);
  assert.equal(result.selectedCount,1);assert.equal(result.activeCount,result.direct.length);
  for(const direct of result.direct){const other=direct.source===n.id?direct.target:direct.source;assert(result.related.includes(other));}
  vm.runInContext('closeDrawer(false)',context);
  assert.equal(vm.runInContext('selected===null&&!drawerOpen&&svg.querySelectorAll(".component").every(x=>!x.classList.contains("dim"))',context),true);
  count++;
 }
}
vm.runInContext('applyTheme("light")',context);assert.equal(rootEl.dataset.theme,'light');assert.equal(context.localStorage.getItem('aits-explorer-theme'),'light');
vm.runInContext('applyTheme("dark")',context);assert.equal(rootEl.dataset.theme,'dark');
console.log('Passed',count,'component focus/open/close cases, all five sections, direct-neighbor states and theme preference logic.');
