"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const cfg = window.DOCFLOW_CONFIG;
  const SESSION_KEY = "aits.docflow.session";
  const PKCE_KEY = "aits.docflow.pkce";
  const docs = new Map();
  const resultCache = new Map();
  let session = null, cursor = null, selectedId = null, selectedFile = null;
  let currentResult = null, busyList = false, busyUpload = false, pollBusy = false;
  let pollTimer = null, noticeTimer = null;
  let resultRequestKey = null;
  const active = d => ["PENDING_UPLOAD","QUEUED","PROCESSING"].includes(d.status);
  const fmtDate = value => {
    if (!value) return "—";
    const dt = new Date(value);
    return Number.isNaN(dt.getTime()) ? "—" : dt.toLocaleString(undefined, {month:"short",day:"numeric",year:"numeric",hour:"numeric",minute:"2-digit"});
  };
  const fmtSize = v => Number(v) >= 1048576 ? (Number(v)/1048576).toFixed(1)+" MB" : Number(v)>=1024 ? (Number(v)/1024).toFixed(1)+" KB" : Number(v)+" B";
  const text = (tag, value, cls) => {
    const e = document.createElement(tag); e.textContent = value == null ? "" : String(value);
    if (cls) e.className = cls; return e;
  };
  const button = (label, fn, cls="secondary") => {
    const e = text("button", label, cls); e.type = "button"; e.addEventListener("click", fn); return e;
  };
  const b64url = bytes => btoa(String.fromCharCode(...new Uint8Array(bytes))).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
  const random = size => b64url(crypto.getRandomValues(new Uint8Array(size)));
  const decodeJwt = token => {
    try {
      const part = token.split(".")[1].replace(/-/g,"+").replace(/_/g,"/");
      return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(part+"=".repeat((4-part.length%4)%4)), c=>c.charCodeAt(0))));
    } catch (_) { return {}; }
  };
  function showLogin(message="") {
    $("workspace").hidden = true; $("loginView").hidden = false;
    $("loginMessage").textContent = message; $("signInButton").disabled = !cfg;
    for (const dialog of [$("uploadDialog"), $("detailDialog")]) if (dialog.open) dialog.close();
    if (pollTimer) clearInterval(pollTimer); pollTimer = null;
  }
  function clearSession() {
    session = null; sessionStorage.removeItem(SESSION_KEY); sessionStorage.removeItem(PKCE_KEY);
    docs.clear(); resultCache.clear(); selectedId = null; currentResult = null; resultRequestKey = null;
    $("documentRows").replaceChildren(); $("resultPages").replaceChildren(); $("detailMetadata").replaceChildren(); $("detailName").textContent="Document"; $("detailDocId").textContent=""; $("detailStatusPanel").replaceChildren(); $("detailActions").replaceChildren(); selectedFile=null; $("fileInput").value="";
  }
  function showNotice(message, tone="", duration=8000) {
    clearTimeout(noticeTimer); const n=$("notice"); n.className="notice "+tone;
    n.textContent=message; n.hidden=false;
    if ($("detailDialog").open) { const d=$("detailMessage"); d.textContent=message; d.className="inline-note "+(tone==="error"?"error":""); }
    if (duration) noticeTimer=setTimeout(()=> {n.hidden=true;},duration);
  }
  function storageSession() {
    try { return JSON.parse(sessionStorage.getItem(SESSION_KEY)||"null"); } catch (_) { return null; }
  }
  function hasSession() { return !!session?.accessToken && session.expiresAt > Date.now()+15000; }
  async function beginSignIn() {
    if (!cfg) return;
    const btn=$("signInButton"); btn.disabled=true; $("loginMessage").textContent="Redirecting to secure sign-in…";
    try {
      const verifier=random(64), state=random(32);
      const challenge=b64url(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(verifier)));
      sessionStorage.setItem(PKCE_KEY,JSON.stringify({verifier,state,started:Date.now()}));
      const u = new URL(cfg.authUrl+"/oauth2/authorize");
      u.search = new URLSearchParams({client_id:cfg.clientId,response_type:"code",scope:"openid email docflow/documents",redirect_uri:cfg.portalUrl,
        state,code_challenge_method:"S256",code_challenge:challenge});
      location.assign(u.href);
    } catch (_) {btn.disabled=false; $("loginMessage").textContent="Unable to start sign-in. Reload and try again.";}
  }
  async function exchangeCode(code,state) {
    const raw=sessionStorage.getItem(PKCE_KEY); sessionStorage.removeItem(PKCE_KEY);
    let pkce; try {pkce=JSON.parse(raw||"null");} catch (_) {pkce=null;}
    if (!pkce || state!==pkce.state || Date.now()-pkce.started>15*60*1000) throw new Error("Sign-in session expired. Please sign in again.");
    const resp=await fetch(cfg.authUrl+"/oauth2/token",{method:"POST",cache:"no-store",
      headers:{"Content-Type":"application/x-www-form-urlencoded"},
      body:new URLSearchParams({grant_type:"authorization_code",client_id:cfg.clientId,code,redirect_uri:cfg.portalUrl,code_verifier:pkce.verifier})});
    if (!resp.ok) throw new Error("Sign-in could not be completed. Please try again.");
    const tokens=await resp.json();
    if (!tokens.access_token || !tokens.expires_in) throw new Error("Sign-in returned an incomplete session.");
    // Only the short-lived access token is retained in this tab. ID token is used
    // solely to display the email; the refresh token is intentionally discarded.
    const idClaims=decodeJwt(tokens.id_token||"");
    session={accessToken:tokens.access_token, expiresAt:Date.now()+Number(tokens.expires_in)*1000,email:idClaims.email||"Employee"};
    sessionStorage.setItem(SESSION_KEY,JSON.stringify(session));
  }
  function signOut() {
    clearSession(); showLogin("Signing out…");
    const u=new URL(cfg.authUrl+"/logout");
    u.search=new URLSearchParams({client_id:cfg.clientId,logout_uri:cfg.portalUrl});
    location.assign(u.href);
  }
  async function api(path,method="GET",body=null) {
    if (!hasSession()) {clearSession();showLogin("Your session expired. Please sign in again.");throw new Error("Session expired.");}
    const headers={Authorization:"Bearer "+session.accessToken};
    if (body!==null) headers["Content-Type"]="application/json";
    const resp=await fetch(cfg.apiUrl+"/portal/documents"+path,{method,headers,cache:"no-store",body:body===null?undefined:JSON.stringify(body)});
    if (resp.status===401) {clearSession();showLogin("Your session expired. Please sign in again.");throw new Error("Session expired.");}
    const data=await resp.json().catch(()=>({}));
    if (!resp.ok) throw new Error(data.message||("Request failed (HTTP "+resp.status+")."));
    return data;
  }
  function mergeDoc(d) {
    if (!d?.documentId) return;
    const old=docs.get(d.documentId);
    // The owner GSI is eventually consistent. Never overwrite a newer direct
    // document status with an older index snapshot.
    if (!old || String(d.updatedAt||"")>=String(old.updatedAt||"")) docs.set(d.documentId,{...d});
  }
  function statusInfo(d) {
    if (d.scanStatus==="THREATS_FOUND") return ["Blocked","danger"];
    if (d.status==="COMPLETED") return ["Completed","success"];
    if (d.status==="FAILED") return ["Failed","danger"];
    if (d.status==="PROCESSING") return ["Extracting text","info"];
    if (d.status==="QUEUED") return d.scanStatus==="NO_THREATS_FOUND"?["Queued","info"]:["Scanning","warning"];
    if (d.status==="PENDING_UPLOAD") return ["Awaiting upload","warning"];
    return [d.status||"Unknown","warning"];
  }
  function scanInfo(d) {
    if (d.scanStatus==="NO_THREATS_FOUND") return ["✓ Clean","clean"];
    if (d.scanStatus==="THREATS_FOUND") return ["! Threat detected","threat"];
    if (d.status==="FAILED") return [d.scanStatus==="UNSUPPORTED"?"Unsupported scan":"Not approved","threat"];
    if (d.scanStatus==="PENDING" || d.status==="QUEUED") return ["Scan pending","pending"];
    return ["Not scanned","unknown"];
  }
  function sortedDocs() {return [...docs.values()].sort((a,b)=>String(b.createdAt||"").localeCompare(String(a.createdAt||"")));}
  function renderList() {
    const all=sortedDocs();
    $("countAll").textContent=all.length; $("countProgress").textContent=all.filter(active).length;
    $("countCompleted").textContent=all.filter(d=>d.status==="COMPLETED").length;
    $("countFailed").textContent=all.filter(d=>d.status==="FAILED").length;
    const q=$("searchInput").value.trim().toLowerCase(), filter=$("statusFilter").value;
    const visible=all.filter(d=>(d.filename||"").toLowerCase().includes(q)&&(filter==="all"||(filter==="progress"?active(d):d.status===filter.toUpperCase())));
    $("recordCount").textContent=visible.length+" of "+all.length+" loaded document"+(all.length===1?"":"s")+(cursor?" · more available":"");
    $("documentRows").replaceChildren();
    for (const d of visible) {
      const row=document.createElement("tr");
      const cell=document.createElement("td"), fc=text("div","","file-cell");
      const ext=(d.filename||"").split(".").pop().toUpperCase();
      fc.append(text("div",ext==="JPEG"?"JPG":ext,"file-badge "+(ext==="PDF"?"":"image")));
      const nameBox=document.createElement("div");
      const name=text("div",d.filename,"file-name");name.title=d.filename||"";
      nameBox.append(name,text("div",fmtSize(d.sizeBytes),"file-size"));fc.append(nameBox);cell.append(fc);row.append(cell);
      row.append(text("td",fmtDate(d.createdAt)));
      const s=document.createElement("td"), [status,tone]=statusInfo(d); s.append(text("span",status,"pill "+tone)); row.append(s);
      const scan=document.createElement("td"), [scanLabel,scanClass]=scanInfo(d);scan.append(text("span",scanLabel,"scan-label "+scanClass));row.append(scan);
      row.append(text("td",d.pageCount??"—"));
      const a=document.createElement("td");a.append(button("View",()=>openDetail(d.documentId),"view-button"));row.append(a);
      $("documentRows").append(row);
    }
    $("emptyState").hidden=visible.length!==0||busyList;
    $("emptyTitle").textContent=all.length?"No matching documents":"No documents yet";
    $("emptyMessage").textContent=all.length?"Try changing the search or status filter.":"Upload a purchase order, receipt, invoice or report to get started.";
    $("emptyUpload").hidden=!!all.length;
    $("loadMore").hidden=!cursor;
  }
  async function loadList(more=false) {
    if (busyList || !hasSession()) return;
    busyList=true;$("refreshButton").disabled=true;$("loadMore").disabled=true;renderList();
    try {
      const data=await api(more&&cursor?"?cursor="+encodeURIComponent(cursor):"");
      (data.documents||[]).forEach(mergeDoc);cursor=data.nextCursor||null;
      $("refreshLabel").textContent="Refreshed "+new Date().toLocaleTimeString();
    } catch (e) {showNotice(e.message,"error",0);}
    finally {busyList=false;$("refreshButton").disabled=false;$("loadMore").disabled=false;renderList();}
  }
  async function pollActive() {
    if (pollBusy||!hasSession()||document.hidden) return;
    pollBusy=true;
    try {
      const jobs=sortedDocs().filter(active).slice(0,8);
      for (const j of jobs) {
        try {
          const fresh=await api("/"+j.documentId);const before=docs.get(j.documentId)?.status;mergeDoc(fresh);
          if (selectedId===j.documentId && $("detailDialog").open) await renderDetail(fresh);
          if (fresh.status!==before&&fresh.status==="COMPLETED") showNotice(fresh.filename+" is ready to review.","success");
          if (fresh.status!==before&&fresh.status==="FAILED") showNotice(fresh.scanStatus==="THREATS_FOUND"?fresh.filename+" was blocked by malware protection.":fresh.filename+" could not be processed.","error");
        } catch (_) { /* manual refresh surfaces errors; session expiry is handled by api() */ }
      }
      if (jobs.length) renderList();
    } finally {pollBusy=false;}
  }
  function setFile(file) {
    selectedFile=null;$("submitFile").disabled=true;
    const note=$("uploadMessage");note.className="inline-note";note.textContent="Files are screened for malware before processing.";
    $("fileTitle").textContent="Choose a file or drag it here";$("fileInfo").textContent="PDF, image or scanned document";
    if (!file) return;
    const ext=(file.name.split(".").pop()||"").toLowerCase();
    if (!["pdf","png","jpg","jpeg"].includes(ext)||file.size<1||file.size>10485760||!/^[A-Za-z0-9][A-Za-z0-9 ._-]{0,119}$/.test(file.name)) {
      note.className="inline-note error";note.textContent="Choose a 1-byte to 10 MB PDF, PNG or JPEG with a simple filename (letters, numbers, spaces, periods, hyphens or underscores).";return;
    }
    selectedFile=file;$("fileTitle").textContent=file.name;$("fileInfo").textContent=fmtSize(file.size);
    $("submitFile").disabled=false;
  }
  function openUpload() {if(busyUpload)return;$("fileInput").value="";setFile(null);$("uploadDialog").showModal();}
  function closeUpload() {if(!busyUpload)$("uploadDialog").close();}
  async function submitFile(e) {
    e.preventDefault();
    if (!selectedFile||busyUpload) return;
    busyUpload=true;$("submitFile").disabled=true;$("cancelUpload").disabled=true;$("closeUpload").disabled=true;
    const note=$("uploadMessage"), file=selectedFile, ext=file.name.split(".").pop().toLowerCase();
    const mime={pdf:"application/pdf",png:"image/png",jpg:"image/jpeg",jpeg:"image/jpeg"}[ext];
    let id=null;
    try {
      note.textContent="Preparing secure upload…";note.className="inline-note";
      const data=await api("","POST",{filename:file.name,contentType:mime,sizeBytes:file.size});
      id=data.documentId;
      if (!data.upload?.url||!data.upload?.fields||!id) throw new Error("Upload authorization was incomplete.");
      // The ID is registered now; immediately render it even if index propagation lags.
      mergeDoc({documentId:id,filename:file.name,contentType:mime,sizeBytes:file.size,status:"PENDING_UPLOAD",attempt:0,createdAt:new Date().toISOString(),updatedAt:""});
      renderList();
      note.textContent="Uploading directly to secure storage…";
      const form=new FormData();for(const [key,value] of Object.entries(data.upload.fields)) form.append(key,value);
      form.append("file",new File([file],file.name,{type:mime}));
      const response=await fetch(data.upload.url,{method:"POST",body:form,cache:"no-store"});
      if (!response.ok) throw new Error("Storage rejected the upload (HTTP "+response.status+").");
      note.textContent="Upload accepted. Waiting for malware screening.";
      try{mergeDoc(await api("/"+id));}catch(_){}
      $("uploadDialog").close();renderList();showNotice("Upload accepted: "+file.name+". Security screening will run automatically.","success");
      void openDetail(id);
    } catch (err) {
      note.textContent=err.message+(id?" The registered document may remain awaiting upload.":"");note.className="inline-note error";
      if(id)renderList();
    } finally {busyUpload=false;$("cancelUpload").disabled=false;$("closeUpload").disabled=false;$("submitFile").disabled=!selectedFile;}
  }
  function detailBanner(d) {
    if (d.scanStatus==="THREATS_FOUND") return ["Threat detected — access blocked","GuardDuty detected a threat. The file is isolated in private storage. Text extraction and retry are blocked.","threat"];
    if (d.status==="FAILED") return ["Processing failed","The document could not be processed. "+(d.retryable&&Number(d.attempt)<3?"You can request a new processing attempt.":"Submit a corrected file or contact the administrator."),"warning"];
    if (d.status==="COMPLETED") return ["Document completed","The document passed security screening and text extraction is ready.","clean"];
    if (d.status==="PROCESSING") return ["Extracting text","The scan was clean. Document text is being extracted.",""];
    if (d.status==="QUEUED") return d.scanStatus==="NO_THREATS_FOUND"?["Scan passed","The document is queued for processing.","clean"]:["Awaiting malware scan","The file cannot be read by the processing workflow until a clean scan is recorded.",""];
    return ["Awaiting upload","The submission has been registered. Waiting for object storage confirmation.",""];
  }
  function metaPair(label,value) {const div=document.createElement("div");div.append(text("dt",label),text("dd",value??"—"));return div;}
  async function openDetail(id) {
    selectedId=id;currentResult=null;resultRequestKey=null;$("resultSection").hidden=true; $("detailMessage").textContent="";
    $("resultPages").replaceChildren();
    if (!$("detailDialog").open)$("detailDialog").showModal();
    if (docs.has(id)) await renderDetail(docs.get(id));
    try {const d=await api("/"+id);mergeDoc(d);renderList();if(selectedId===id&&$("detailDialog").open) await renderDetail(d);}
    catch(e) {showNotice(e.message,"error");}
  }
  async function renderDetail(d) {
    if (selectedId!==d.documentId||!$("detailDialog").open) return;
    $("detailName").textContent=d.filename||"Document";$("detailDocId").textContent=d.documentId;
    const [title,desc,cls]=detailBanner(d), banner=$("detailStatusPanel");banner.className="detail-banner "+cls;
    banner.replaceChildren(text("strong",title),text("p",desc));
    const m=$("detailMetadata");
    m.replaceChildren(metaPair("Submitted",fmtDate(d.createdAt)),metaPair("File size",fmtSize(d.sizeBytes)),metaPair("Status",statusInfo(d)[0]),
      metaPair("Security scan",d.scanStatus||"Not yet scanned"),metaPair("Attempt",d.attempt??"—"),metaPair("Pages",d.pageCount??"—"));
    if(d.failureCode)m.append(metaPair("Failure code",d.failureCode),metaPair("Failure stage",d.failureStage),metaPair("Retry permitted",d.retryable?"Yes":"No"));
    if(d.completedAt)m.append(metaPair("Completed",fmtDate(d.completedAt)));
    const actions=$("detailActions");actions.replaceChildren(button("Refresh status",async()=>{try{const fresh=await api("/"+d.documentId);mergeDoc(fresh);renderList();await renderDetail(fresh);}catch(e){showNotice(e.message,"error");}}));
    if (d.status==="COMPLETED") {
      if(d.scanStatus==="NO_THREATS_FOUND")actions.append(button("Download original",()=>downloadSource(d)));
      actions.append(button("Download text",()=>downloadResult(d,"txt")),button("Download JSON",()=>downloadResult(d,"json")));
      const key=d.documentId+":"+d.attempt;
      if (resultRequestKey!==key) {
        resultRequestKey=key;$("resultSection").hidden=false;$("resultSummary").textContent="Loading extracted text…";
        $("resultPages").replaceChildren();
        try {const result=await getResult(d);if(selectedId===d.documentId && resultRequestKey===key && $("detailDialog").open) setResult(result);}
        catch(e) {if(selectedId===d.documentId){$("resultSummary").textContent=e.message;resultRequestKey=null;}}
      }
    } else {
      $("resultSection").hidden=true;currentResult=null;resultRequestKey=null;
      if(d.status==="FAILED"&&d.retryable&&Number(d.attempt)<3&&d.scanStatus!=="THREATS_FOUND")actions.append(button("Retry processing",()=>retryDoc(d),"primary"));
    }
  }
  async function retryDoc(d) {
    try {
      const r=await api("/"+d.documentId+"/retry","POST",{});
      showNotice("Retry requested — attempt "+r.nextAttempt+".","success");
      // The actual new attempt is set by the dispatcher; don't fabricate its status.
      const id=d.documentId;
      for(let i=0;i<12;i++){
        await new Promise(resolve=>setTimeout(resolve,1500));if(!hasSession())break;
        const fresh=await api("/"+id);mergeDoc(fresh);renderList();
        if(selectedId===id&&$("detailDialog").open) await renderDetail(fresh);
        if(Number(fresh.attempt)>=Number(r.nextAttempt))break;
      }
    }catch(e){showNotice(e.message,"error");}
  }
  async function getResult(d) {
    const key=d.documentId+":"+d.attempt;if(resultCache.has(key))return resultCache.get(key);
    const r=await api("/"+d.documentId+"/results");
    const resp=await fetch(r.downloadUrl,{cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer"});
    if(!resp.ok)throw new Error("Unable to retrieve extracted text (HTTP "+resp.status+").");
    const result=await resp.json();resultCache.set(key,result);return result;
  }
  function setResult(result) {
    currentResult=result;$("resultSection").hidden=false;
    $("resultSummary").textContent=(result.pageCount??0)+" page(s) · "+(result.lineCount??0)+" extracted lines";
    $("pageFilter").replaceChildren(new Option("All pages","all"));
    const pages=[...new Set((result.lines||[]).map(l=>Number(l.page)||1))].sort((a,b)=>a-b);
    for(const page of pages)$("pageFilter").append(new Option("Page "+page,String(page)));
    $("resultSearch").value="";renderResultPages();
  }
  function highlightLine(line,query) {
    const p=text("p","","ocr-line");
    if(!query){p.textContent=line;return p;}
    const lo=line.toLowerCase(), q=query.toLowerCase();let start=0,ix;
    while((ix=lo.indexOf(q,start))!==-1){p.append(document.createTextNode(line.slice(start,ix)),text("mark",line.slice(ix,ix+q.length)));start=ix+q.length;}
    p.append(document.createTextNode(line.slice(start)));return p;
  }
  function renderResultPages() {
    if(!currentResult)return;
    const holder=$("resultPages");holder.replaceChildren();
    const q=$("resultSearch").value.trim().toLowerCase(), selected=$("pageFilter").value, groups=new Map();
    for(const line of currentResult.lines||[]){
      const page=Number(line.page)||1,t=String(line.text??"");
      if((selected!=="all"&&page!==Number(selected))||(q&&!t.toLowerCase().includes(q)))continue;
      if(!groups.has(page))groups.set(page,[]);groups.get(page).push(t);
    }
    for(const [page,lines] of [...groups.entries()].sort((a,b)=>a[0]-b[0])){
      const sheet=text("article","","page-sheet");sheet.append(text("div","Page "+page,"page-label"));
      for(const line of lines)sheet.append(highlightLine(line,q));holder.append(sheet);
    }
    if(!groups.size)holder.append(text("div",q?"No matching text.":"No text lines were extracted.","empty-state"));
  }
  function resultText(r) {
    if(!Array.isArray(r.lines))return String(r.text||"");
    let last=null,out=[];
    for(const line of r.lines){if(last!==line.page){if(last!==null)out.push("");out.push("========== PAGE "+line.page+" ==========");last=line.page;}out.push(String(line.text??""));}
    return out.join("\n")+"\n";
  }
  function saveBlob(data,type,name) {
    const url=URL.createObjectURL(new Blob([data],{type}));const a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  async function downloadResult(d,format) {
    try {const r=await getResult(d),base=d.filename.replace(/\.[^.]+$/,"");
      if(format==="json")saveBlob(JSON.stringify(r,null,2),"application/json",base+"-extracted.json");
      else saveBlob(resultText(r),"text/plain;charset=utf-8",base+"-extracted.txt");
    }catch(e){showNotice(e.message,"error");}
  }
  async function downloadSource(d) {
    try {const r=await api("/"+d.documentId+"/source");const a=document.createElement("a");
      a.href=r.downloadUrl;a.download=d.filename;a.rel="noreferrer";document.body.append(a);a.click();a.remove();
    }catch(e){showNotice(e.message,"error");}
  }
  function bind() {
    $("signInButton").addEventListener("click",beginSignIn);$("signOutButton").addEventListener("click",signOut);
    for(const id of ["uploadButton","uploadNav","emptyUpload"])$(id).addEventListener("click",openUpload);
    $("documentsNav").addEventListener("click",()=>{$("searchInput").value="";$("statusFilter").value="all";renderList();});
    $("closeUpload").addEventListener("click",closeUpload);$("cancelUpload").addEventListener("click",closeUpload);
    $("uploadDialog").addEventListener("cancel",e=>{if(busyUpload)e.preventDefault();});
    $("closeDetail").addEventListener("click",()=>$("detailDialog").close());
    $("detailDialog").addEventListener("close",()=>{selectedId=null;resultRequestKey=null;currentResult=null;});
    $("searchInput").addEventListener("input",renderList);$("statusFilter").addEventListener("change",renderList);
    $("refreshButton").addEventListener("click",()=>loadList());$("loadMore").addEventListener("click",()=>loadList(true));
    $("fileInput").addEventListener("change",()=>setFile($("fileInput").files[0]));
    const drop=$("dropZone");
    for(const evt of ["dragenter","dragover"])drop.addEventListener(evt,e=>{e.preventDefault();if(!busyUpload)drop.classList.add("drag");});
    for(const evt of ["dragleave","drop"])drop.addEventListener(evt,e=>{e.preventDefault();drop.classList.remove("drag");});
    drop.addEventListener("drop",e=>{if(!busyUpload){if(e.dataTransfer.files.length!==1){setFile(null);$("uploadMessage").textContent="Choose one document at a time.";return;}setFile(e.dataTransfer.files[0]);}});
    $("uploadForm").addEventListener("submit",submitFile);
    $("pageFilter").addEventListener("change",renderResultPages);$("resultSearch").addEventListener("input",renderResultPages);
    $("copyText").addEventListener("click",async()=>{if(currentResult)try{await navigator.clipboard.writeText(resultText(currentResult));$("copyText").textContent="Copied";setTimeout(()=>$("copyText").textContent="Copy text",1700);}catch(e){showNotice("Clipboard unavailable. Use Download text instead.","error");}});
  }
  async function init() {
    bind();
    if(!cfg||!cfg.apiUrl||!cfg.authUrl||!cfg.clientId||!cfg.portalUrl){showLogin("The portal configuration is not deployed. Contact your administrator.");return;}
    const params=new URLSearchParams(location.search),code=params.get("code"),state=params.get("state"),error=params.get("error");
    if(code||error){history.replaceState(null,"",location.pathname);$("signInButton").disabled=true;$("loginMessage").textContent="Completing secure sign-in…";
      try{if(error)throw new Error("Sign-in was not completed. Please try again.");await exchangeCode(code,state);}
      catch(e){clearSession();showLogin(e.message);return;}
    }else session=storageSession();
    if(!hasSession()){clearSession();showLogin();return;}
    $("loginView").hidden=true;$("workspace").hidden=false;$("accountName").textContent=session.email;
    $("avatar").textContent=(session.email||"A")[0].toUpperCase();await loadList();
    pollTimer=setInterval(()=>{if(!hasSession()){clearSession();showLogin("Your session expired. Please sign in again.");}else void pollActive();},5000);
  }
  void init();
})();
