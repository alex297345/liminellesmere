{
// The owner's review page: every suggestion with a close-up of its spot, to approve or deny.
const $=i=>document.getElementById(i),el=(t,c,s)=>{const e=document.createElement(t);if(c)e.className=c;if(s!=null)e.textContent=s;return e},SHOTS=window.MAPDATA.shots,W=3133,H=4333,NS="http://www.w3.org/2000/svg";
const toPx=([x,y])=>[(5700-x)/3,(y+7700)/3],state=(s,bad)=>{$("state").textContent=s;$("state").className=bad?"bad":""};
const TABS=[["pending","Waiting"],["approved","Approved"],["denied","Denied"],["hidden","Hidden"]],EMPTY={pending:"Nothing is waiting for you.",approved:"Nothing approved yet.",denied:"Nothing denied.",hidden:"No hidden notes."};
let notes=[],rev="",tab="pending",busy=false;
const api=async(m,u,b)=>{let r,j={};try{r=await fetch(u,{method:m,body:b&&JSON.stringify(b),headers:b?{"content-type":"application/json"}:{}})}catch{throw Error("No connection. Please try again.")}if(r.status===204)return null;try{j=await r.json()}catch{}if(!r.ok)throw Error(j.error||"Something went wrong. Please try again.");return j};
const mini=n=>{const d=el("div","mini");
  if(n.photo!=null&&n.uv&&SHOTS[n.photo]){d.classList.add("shot");const i=el("img");i.src=`shots/${String(n.photo).padStart(2,"0")}.jpg`;i.alt="In-game picture: "+SHOTS[n.photo][0];i.loading="lazy";const p=el("div","pin");p.append(el("span",0,n.num));p.style.left=n.uv[0]*100+"%";p.style.top=n.uv[1]*100+"%";d.append(i,p);return d}
  const P=n.pts.map(toPx),xs=P.map(p=>p[0]),ys=P.map(p=>p[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),box=el("div","in"),im=el("img"),s=document.createElementNS(NS,"svg");
  im.src=`img/${n.layer}.jpg`;im.alt="";im.loading="lazy";s.setAttribute("viewBox",`0 0 ${W} ${H}`);
  const add=(t,a,c)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(c)e.setAttribute("class",c);s.append(e)},line=(a,b,c)=>add("path",{d:`M${a[0]} ${a[1]}L${b[0]} ${b[1]}`},c);
  if(n.t==="area")add("rect",{x:x0,y:y0,width:x1-x0,height:y1-y0});else if(n.t==="draw")add("polyline",{points:P.map(p=>p.join()).join(" ")});else if(n.t==="wall"||n.t==="nowall")line(P[0],P[1],n.t==="wall"?"new":"gone");
  else if(n.t==="door"||n.t==="nodoor"){const h=Math.max(8,n.w/6),[a,b]=P[0];line(n.dir?[a,b-h]:[a-h,b],n.dir?[a,b+h]:[a+h,b],n.t==="door"?"new":"gone")}
  box.append(im,s);d.append(box);let p=null;if(n.t==="pin"||n.t==="photo"){p=el("div","pin");p.append(el("span",0,n.num));d.append(p)}
  d.fit=()=>{const w=d.clientWidth,h=d.clientHeight;if(!w)return;const k=Math.min(.8,Math.max(.12,Math.min(w*.7/Math.max(1,x1-x0),h*.7/Math.max(1,y1-y0)))),x=w/2-(x0+x1)/2*k,y=h/2-(y0+y1)/2*k;box.style.transform=`translate(${x}px,${y}px) scale(${k})`;if(p){p.style.left=P[0][0]*k+x+"px";p.style.top=P[0][1]*k+y+"px"}};return d};
const when=s=>new Date(s).toLocaleString(undefined,{day:"numeric",month:"short",hour:"numeric",minute:"2-digit"});
const SAID={approved:"approved. Everyone can see it now.",denied:"denied.",hidden:"hidden from everyone else.",pending:"moved back to waiting."};
const put=async(n,change,quiet)=>{if(busy)return;busy=true;const old={status:n.status,reply:n.reply};try{const r=await api("PATCH","/api/notes/"+n.id,change);Object.assign(n,r);draw();if(!quiet){state(`Number ${n.num} ${SAID[n.status]}`);const u=el("button","ghost","Undo");u.onclick=()=>put(n,old);$("state").append(u)}}catch(x){state(x.message,1);draw()}busy=false};
const card=n=>{const li=el("li"),b=el("div","in2"),acts=el("div","acts"),lab=el("label",0,"Reply (optional, shown with it)"),t=el("textarea");t.id="r"+n.id;lab.htmlFor=t.id;t.value=n.reply;t.maxLength=1000;const btn=(c,s,st)=>{const q=el("button",c,s);q.onclick=()=>put(n,{status:st,reply:t.value});acts.append(q)};
  b.append(el("div","txt",n.text||"(photo only)"),el("div","meta",`Number ${n.num}, ${n.kind}${n.game?", "+({cs2:"CS2 only",tf2:"TF2",koth:"TF2 King of the Hill",cp:"TF2 control points"}[n.game]):""}${n.visitor?", from "+(n.name||"a visitor without a name"):", your own note"}, ${when(n.made)}${n.done?", done":""}`));
  if(n.pics.length){const p=el("div","pics");for(const x of n.pics){const i=el("img");i.src="/pic/"+x;i.alt="Attached photo";p.append(i)}b.append(p)}
  const r=el("div");r.append(lab,t);b.append(r);
  if(n.status==="pending"){btn("yes","Approve","approved");btn("no","Deny","denied")}else if(n.status==="approved")btn("ghost",n.visitor?"Deny after all":"Hide",n.visitor?"denied":"hidden");else btn("yes",n.status==="denied"?"Approve after all":"Show to everyone","approved");
  if(n.status!=="pending"){const s=el("button","ghost","Save reply");s.onclick=async()=>{await put(n,{reply:t.value},true);state(`Reply to number ${n.num} saved.`)};acts.append(s)}
  const a=el("a",0,"Open on the map");a.href="/#note-"+n.id;if(n.status!=="denied")acts.append(a);b.append(acts);li.append(mini(n),b);return li};
const draw=()=>{$("tabs").replaceChildren(...TABS.map(([k,s])=>{const l=el("label"),r=el("input");r.type="radio";r.name="tab";r.value=k;r.checked=k===tab;l.append(r,el("span",0,`${s} (${notes.filter(n=>n.status===k).length})`));return l}));
  const L=notes.filter(n=>n.status===tab).sort((a,b)=>tab==="pending"?a.num-b.num:b.num-a.num);$("cards").replaceChildren(...L.map(card));if(!L.length)$("cards").append(Object.assign(el("li","empty",EMPTY[tab])));size()};
const size=()=>{for(const d of document.querySelectorAll(".mini"))d.fit?.()};addEventListener("resize",size);
const load=async()=>{const r=await api("GET","/api/notes?rev="+rev);if(!r)return;$("login").classList.toggle("on",!r.owner);$("out").hidden=!r.owner;$("tabs").hidden=!r.owner;if(!r.owner){notes=[];rev="";$("cards").replaceChildren();state("");return}rev=r.rev;notes=r.notes;if(!busy)state("");draw()};
$("tabs").onchange=e=>{tab=e.target.value;state("");draw()};
$("login").onsubmit=async e=>{e.preventDefault();try{await api("POST","/api/login",{password:$("pw").value});$("pw").value="";await load()}catch(x){state(x.message,1)}};
$("out").onclick=async()=>{try{await api("POST","/api/logout",{});rev="";await load();state("Signed out.")}catch(x){state(x.message,1)}};
const again=()=>{if(!document.hidden&&!busy&&!$("cards").contains(document.activeElement)&&!$("login").classList.contains("on"))load().catch(()=>{})};setInterval(again,60000);addEventListener("visibilitychange",again);
load().catch(x=>state(x.message,1));
}
