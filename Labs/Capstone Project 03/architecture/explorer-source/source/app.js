'use strict';
const $=id=>document.getElementById(id);
const ns='http://www.w3.org/2000/svg', xlink='http://www.w3.org/1999/xlink';
const viewLabels={overview:'Architecture overview',audit:'Cloud audit',discovery:'Data discovery',integration:'DocFlow integration',access:'Identity and access',monitoring:'Activity monitoring'};
let view='overview',selected=null,theme='dark',svg=null,zoom=1,exactFit=false,drawerOpen=false;
let motionEnabled=!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const stage=$('diagram-stage'),diagram=$('diagram'),main=$('main'),drawer=$('drawer');
const storage={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
function nodeEl(id){return svg?.querySelector('[data-instance="'+id+'"]')||null}
function modelNode(id){return MODEL.views[view].nodes.find(n=>n.id===id)}
function iconFor(key){return MODEL.icons[key+(theme==='light'&&MODEL.icons[key+'-light']?'-light':'')]||MODEL.icons[key]}
function applyTheme(next,persist=true){
 theme=next==='light'?'light':'dark';
 document.documentElement.dataset.theme=theme;
 document.querySelector('meta[name="theme-color"]').content=theme==='light'?'#f3f6fa':'#071321';
 $('theme-label').textContent=theme==='dark'?'Light':'Dark';
 let label='Switch to '+(theme==='dark'?'light':'dark')+' theme';
 $('theme-toggle').setAttribute('aria-label',label);$('theme-toggle').title=label;
 if(svg)svg.querySelectorAll('image[data-light-href]').forEach(el=>{
  const uri=theme==='light'?el.dataset.lightHref:el.dataset.darkHref;
  el.setAttributeNS(xlink,'xlink:href',uri);
 });
 if(selected){const d=MODEL.components[modelNode(selected).key];$('detail-icon').src=iconFor(d.icon)}
 if(persist)storage.set('aits-explorer-theme',theme);
}
function create(tag,cls,text){const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el}
function neighborSets(id){
 const state=MODEL.views[view],node=modelNode(id);
 const direct=state.edges.filter(e=>e.source===id||e.target===id);
 const relatedInstances=new Set(direct.flatMap(e=>[e.source,e.target]));
 relatedInstances.delete(id);
 const semantic=new Set(MODEL.relationships[node.key]||[]);
 for(const [key,list] of Object.entries(MODEL.relationships))if(list.includes(node.key))semantic.add(key);
 // Logical relationships are contextual, not additional packet paths.
 // CloudFormation is a dependency of many resources but is only highlighted
 // when the provisioning component is selected, to keep focused diagrams clear.
 if(node.key!=='cfn')semantic.delete('cfn');
 state.nodes.forEach(n=>{if(n.id!==id&&semantic.has(n.key))relatedInstances.add(n.id)});
 const keys=[...new Set([...direct.flatMap(e=>[e.source,e.target]).map(x=>modelNode(x).key),...semantic])].filter(k=>k!==node.key&&MODEL.components[k]);
 return {direct,relatedInstances,keys};
}
function updateMotion(){
 if(!svg)return;
 if(motionEnabled&&drawerOpen&&selected)svg.unpauseAnimations?.();else svg.pauseAnimations?.();
 $('motion').textContent=motionEnabled?'Pause motion':'Resume motion';
 $('motion').setAttribute('aria-pressed',String(!motionEnabled));
}
function clearMotion(){if(svg)svg.querySelectorAll('.traffic-dot').forEach(el=>el.remove())}
function animateEdge(e,i){
 const route=svg.querySelector('[data-edge="'+e.id+'"]');
 if(!route||e.kind==='policy')return;
 const g=document.createElementNS(ns,'g');g.setAttribute('class','traffic-dot');g.setAttribute('aria-hidden','true');
 const color=route.getAttribute('stroke')||'var(--accent)';
 g.style.setProperty('--dot',color);
 const halo=document.createElementNS(ns,'circle');halo.setAttribute('r','8.5');halo.setAttribute('style','opacity:.24;stroke:none');
 const circle=document.createElementNS(ns,'circle');circle.setAttribute('r','4.5');
 const motion=document.createElementNS(ns,'animateMotion');
 motion.setAttribute('path',route.getAttribute('d'));motion.setAttribute('dur',Math.max(1.15,route.getTotalLength()/155).toFixed(2)+'s');
 motion.setAttribute('begin','-'+(0.12+i*.18).toFixed(2)+'s');motion.setAttribute('repeatCount','indefinite');
 g.append(halo,circle,motion);svg.appendChild(g);
}
function applyFocus(){
 clearMotion();
 if(!selected){
  svg.querySelectorAll('.component').forEach(n=>{n.classList.remove('selected','related','dim');n.setAttribute('aria-pressed','false')});
  svg.querySelectorAll('.connection,.edge-caption').forEach(p=>p.classList.remove('active','dim'));
  $('motion').hidden=true;return;
 }
 const {direct,relatedInstances}=neighborSets(selected),active=new Set(direct.map(e=>e.id));
 svg.querySelectorAll('.component').forEach(n=>{
  const isSelected=n.dataset.instance===selected,isRelated=relatedInstances.has(n.dataset.instance);
  n.classList.toggle('selected',isSelected);n.classList.toggle('related',!isSelected&&isRelated);n.classList.toggle('dim',!isSelected&&!isRelated);
  n.setAttribute('aria-pressed',String(isSelected));
 });
 svg.querySelectorAll('.connection,.edge-caption').forEach(p=>{const yes=active.has(p.dataset.edge||p.dataset.edgeLabel);p.classList.toggle('active',yes);p.classList.toggle('dim',!yes)});
 const flows=direct.filter(e=>e.kind==='flow');
 if(flows.length)flows.forEach(animateEdge);
 $('motion').hidden=flows.length===0;
 updateMotion();
 $('status').textContent=flows.length?'Focused connections · illustrative flow':'Focused relationships · no packet path';
}
function section(title,content,parent){
 const sec=create('section','detail-section'),h=create('h3','',title);sec.append(h,content);parent.append(sec);
}
// Official AWS service references are ordinary user-initiated links, not network calls.
// Longest aliases first ensures "GuardDuty Malware Protection for S3" resolves
// to the feature guide, not the general S3 documentation.
const docTerms=new Map(Object.entries(MODEL.docTerms).map(([name,url])=>[name.toLowerCase(),url]));
const escapeRE=value=>value.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const docsPattern=new RegExp('\\b(?:'+[...docTerms.keys()].sort((a,b)=>b.length-a.length).map(escapeRE).join('|')+')\\b','gi');
function awsLink(label,url,cls='aws-link'){
 const a=create('a',cls,label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';
 a.title='Open official AWS documentation in a new tab';
 return a;
}
function richText(tag,cls,value){
 const el=create(tag,cls),str=String(value);let pos=0;
 // matchAll uses a private copy of the global RegExp, preserving each render.
 for(const m of str.matchAll(docsPattern)){
  const url=docTerms.get(m[0].toLowerCase());
  if(!url)continue;
  if(m.index>pos)el.append(str.slice(pos,m.index));
  el.append(awsLink(m[0],url));pos=m.index+m[0].length;
 }
 if(pos<str.length)el.append(str.slice(pos));
 return el;
}
function configTable(items){
 const dl=create('dl','config');
 for(const [name,value] of items){
  const row=create('div','config-row');row.append(richText('dt','',name),richText('dd','',value));dl.append(row);
 }
 return dl;
}
function stepsList(items){
 const ol=create('ol','steps');for(const step of items)ol.append(richText('li','',step));return ol;
}
function renderDetails(key){
 const d=MODEL.components[key],heading=$('detail-title');
 heading.replaceChildren();
 if(d.docs)heading.append(awsLink(d.title,d.docs,'aws-service-title'));else heading.textContent=d.title;
 $('detail-category').textContent=d.category;$('detail-icon').src=iconFor(d.icon);
 const parent=$('detail-content');parent.replaceChildren();
 section('Overview',richText('p','',d.overview),parent);
 section('Purpose',richText('p','',d.purpose),parent);
 section('Configuration',configTable(d.config),parent);
 section('How it works',stepsList(d.how),parent);
 if(d.security)section('Security',richText('p','',d.security),parent);
 const related=neighborSets(selected).keys;
 if(related.length){
  const chips=create('div','related-chips');
  related.forEach(k=>{
   const b=create('button','button chip',MODEL.relatedLabels[k]||MODEL.components[k].title);
   b.type='button';b.title='Explore '+MODEL.components[k].title+' within the architecture';
   b.setAttribute('aria-label',b.title);b.addEventListener('click',()=>jumpTo(k));chips.append(b);
  });
  section('Related components',chips,parent);
 }
 $('drawer-scroll').scrollTop=0;
}
function updateSize(){
 if(!svg)return;
 const pad=window.innerWidth<=760?12:24,w=Math.max(90,stage.clientWidth-pad),h=Math.max(90,stage.clientHeight-pad);
 let ideal=Math.min(w,h*1600/735);
 if(!exactFit&&window.innerWidth<=760)ideal=Math.max(ideal,1040);
 let width=Math.max(250,ideal*zoom);
 svg.style.width=width+'px';svg.style.height=(width*735/1600)+'px';
 diagram.style.width=Math.max(stage.clientWidth,width+pad)+'px';
 diagram.style.height=Math.max(stage.clientHeight,width*735/1600+pad)+'px';
 $('zoom-out').disabled=zoom<=.5;
 $('zoom-in').disabled=zoom>=3.5;
}
function revealNode(id){
 const n=nodeEl(id);if(!n)return;
 const b=n.getBoundingClientRect(),s=stage.getBoundingClientRect();
 if(b.left<s.left+10||b.right>s.right-10)stage.scrollLeft+=(b.left+b.right-s.left-s.right)/2;
 if(b.top<s.top+10||b.bottom>s.bottom-10)stage.scrollTop+=(b.top+b.bottom-s.top-s.bottom)/2;
}
function selectNode(id,keyboard=false){
 if(!modelNode(id))return;
 selected=id;drawerOpen=true;main.classList.add('focus-open');drawer.inert=false;drawer.setAttribute('aria-hidden','false');
 $('drawer-label').textContent='Component focus';$('about').setAttribute('aria-expanded','false');
 renderDetails(modelNode(id).key);applyFocus();
 $('instruction').textContent='Click another component or close focus';
 if(keyboard)$('close-drawer').focus({preventScroll:true});
 updateSize();requestAnimationFrame(()=>revealNode(id));
 // After the expanding layout settles, retain the selected resource in view.
 window.setTimeout(()=>{if(selected===id){updateSize();revealNode(id)}},270);
}
function closeDrawer(restore=true){
 const previous=selected,wasAbout=drawerOpen&&!selected;
 $('about').setAttribute('aria-expanded','false');
 selected=null;drawerOpen=false;main.classList.remove('focus-open');drawer.inert=true;drawer.setAttribute('aria-hidden','true');
 if(svg){applyFocus();svg.pauseAnimations?.()}
 $('instruction').textContent='Select any component to explore';$('status').textContent=viewLabels[view];
 updateSize();
 if(restore&&previous){const node=nodeEl(previous);if(node)node.focus({preventScroll:true})}
 else if(restore&&wasAbout)$('about').focus({preventScroll:true});
}
function openAbout(){
 if(drawerOpen&&!selected){closeDrawer();return;}
 selected=null;drawerOpen=true;main.classList.add('focus-open');drawer.inert=false;drawer.setAttribute('aria-hidden','false');
 $('drawer-label').textContent='Project introduction';$('about').setAttribute('aria-expanded','true');
 const d=MODEL.intro;$('detail-title').textContent=d.title;$('detail-category').textContent=d.category;$('detail-icon').src=MODEL.logo;
 const p=$('detail-content');p.replaceChildren();
 section('Overview',richText('p','',d.overview),p);section('Purpose',richText('p','',d.purpose),p);
 section('Architecture',configTable(d.config),p);
 section('How to use the explorer',stepsList(d.how),p);
 $('drawer-scroll').scrollTop=0;applyFocus();$('instruction').textContent='Select any component to explore';
 $('status').textContent=viewLabels[view];updateSize();$('close-drawer').focus({preventScroll:true});
}
function switchView(next){
 if(!MODEL.views[next])return;
 closeDrawer(false);view=next;zoom=1;exactFit=false;
 for(const b of document.querySelectorAll('.tab')){const active=b.dataset.view===view;b.classList.toggle('active',active);if(active)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')}
 diagram.innerHTML=MODEL.views[view].svg;svg=diagram.firstElementChild;
 svg.querySelectorAll('.component').forEach(n=>n.setAttribute('aria-pressed','false'));
 svg.addEventListener('click',event=>{const n=event.target.closest('.component');if(n)selectNode(n.dataset.instance)});
 svg.addEventListener('keydown',event=>{const n=event.target.closest('.component');if(n&&(event.key==='Enter'||event.key===' ')){event.preventDefault();selectNode(n.dataset.instance,true)}});
 applyTheme(theme,false);updateSize();stage.scrollLeft=stage.scrollTop=0;$('status').textContent=viewLabels[view];
}
function jumpTo(key){
 let matched=MODEL.views[view].nodes.find(n=>n.key===key);
 if(!matched){
  for(const [next,entry] of Object.entries(MODEL.views)){matched=entry.nodes.find(n=>n.key===key);if(matched){switchView(next);break}}
 }
 if(matched)selectNode(matched.id,true);
}
function adjustZoom(delta){
 const centerX=(stage.scrollLeft+stage.clientWidth/2)/Math.max(diagram.offsetWidth,1);
 const centerY=(stage.scrollTop+stage.clientHeight/2)/Math.max(diagram.offsetHeight,1);
 zoom=Math.max(.5,Math.min(3.5,zoom+delta));updateSize();
 stage.scrollLeft=centerX*diagram.offsetWidth-stage.clientWidth/2;stage.scrollTop=centerY*diagram.offsetHeight-stage.clientHeight/2;
}
$('theme-toggle').addEventListener('click',()=>applyTheme(theme==='dark'?'light':'dark'));
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>switchView(b.dataset.view)));
$('close-drawer').addEventListener('click',()=>closeDrawer());
$('about').addEventListener('click',openAbout);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drawerOpen){e.preventDefault();closeDrawer()}});
$('zoom-out').addEventListener('click',()=>adjustZoom(-.25));
$('zoom-in').addEventListener('click',()=>adjustZoom(.25));
$('fit').addEventListener('click',()=>{zoom=1;exactFit=true;updateSize();stage.scrollLeft=stage.scrollTop=0});
$('motion').addEventListener('click',()=>{motionEnabled=!motionEnabled;updateMotion()});
$('fullscreen').addEventListener('click',async()=>{
 try{
  if(document.fullscreenElement)await document.exitFullscreen();
  else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();
  else $('status').textContent='Full screen is unavailable in this browser. Use your browser’s full-screen command.';
 }catch{$('status').textContent='Full screen is unavailable in this browser. Use your browser’s full-screen command.'}
});
document.addEventListener('fullscreenchange',()=>{$('fullscreen').setAttribute('aria-label',document.fullscreenElement?'Exit full screen':'Enter full screen');updateSize()});
window.addEventListener('resize',updateSize);
if('ResizeObserver' in window)new ResizeObserver(updateSize).observe(stage);
let pan=null;
stage.addEventListener('pointerdown',event=>{
 if(event.pointerType!=='mouse'||event.button!==0||event.target.closest('.component')||stage.scrollWidth<=stage.clientWidth&&stage.scrollHeight<=stage.clientHeight)return;
 pan={x:event.clientX,y:event.clientY,sx:stage.scrollLeft,sy:stage.scrollTop,id:event.pointerId};stage.setPointerCapture(event.pointerId);stage.style.cursor='grabbing';
});
stage.addEventListener('pointermove',event=>{if(pan&&pan.id===event.pointerId){stage.scrollLeft=pan.sx+pan.x-event.clientX;stage.scrollTop=pan.sy+pan.y-event.clientY}});
function endPan(){pan=null;stage.style.cursor=''}
stage.addEventListener('pointerup',endPan);stage.addEventListener('pointercancel',endPan);
$('brand').src=MODEL.logo;
applyTheme(storage.get('aits-explorer-theme')||'dark',false);switchView('overview');
