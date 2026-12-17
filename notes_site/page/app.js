{
// The map page. Visitors read approved notes and send suggestions; the signed-in owner sees and changes everything.
// Made from notes_page/src.html; map data (pictures, doors, walls, date) comes from mapdata.js, written by tools/publish_notes.py.
// SHOTS: [name, camera x, camera y, target x, target y] in game units. World to picture: +x is left, +y is down, 3 units a pixel.
const SHOTS=window.MAPDATA.shots;
// PLAN.doors: [x, y, axis of the wall (0 = along x, 1 = along y), width, 1 if it can be walked through]; PLAN.walls: [axis, position across, from, to]
const PLAN=window.MAPDATA.plan;
const $=i=>document.getElementById(i),W=3133,H=4333,X1=5700,Y0=-7700,U=3,KINDS=["Colour or texture","Wrong shape or size","Wrong place","Something missing","Remove this","Idea or question"],LAYERS=["roofs","inside"];
const toPx=(x,y)=>[(X1-x)/U,(y-Y0)/U],toW=(a,b)=>[Math.round(X1-a*U),Math.round(Y0+b*U)];
let owner=false,ready=false,rev="",check="",notes=[],tool="move",cams=true,v={k:.2,x:0,y:0},ed=null,sel=null,shot=-1,filt="open",busy=false,sized=false;
const store=(k,x)=>{try{if(x===undefined)return JSON.parse(localStorage.getItem(k));x===null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(x))}catch{return null}};
const el=(t,c,s)=>{const e=document.createElement(t);if(c)e.className=c;if(s!=null)e.textContent=s;return e};
const state=(s,bad)=>{$("state").textContent=s;$("state").className=bad?"bad":""};
// ---- map view ----
const mapE=$("map"),stage=$("stage");
const lay=()=>{mapE.classList.toggle("far",v.k<.2);stage.style.transform=`translate(${v.x}px,${v.y}px) scale(${v.k})`;for(const m of $("marks").children)m.style.transform=`translate(${m.px*v.k+v.x}px,${m.py*v.k+v.y}px)`};
const clamp=()=>{const w=mapE.clientWidth,h=mapE.clientHeight;v.x=Math.min(w*.6,Math.max(w*.4-W*v.k,v.x));v.y=Math.min(h*.6,Math.max(h*.4-H*v.k,v.y))};
const fitK=()=>Math.min(mapE.clientWidth/W,mapE.clientHeight/H);
const fit=()=>{v.k=fitK();v.x=(mapE.clientWidth-W*v.k)/2;v.y=(mapE.clientHeight-H*v.k)/2;lay()};
const zoom=(f,cx=mapE.clientWidth/2,cy=mapE.clientHeight/2)=>{const k=Math.min(3,Math.max(fitK()*.8,v.k*f));f=k/v.k;v={k,x:cx-(cx-v.x)*f,y:cy-(cy-v.y)*f};clamp();lay()};
const centre=(px,py,k)=>{v.k=Math.max(v.k,k);v.x=mapE.clientWidth/2-px*v.k;v.y=mapE.clientHeight/2-py*v.k;clamp();lay()};
$("zi").onclick=()=>zoom(1.5);$("zo").onclick=()=>zoom(1/1.5);$("fit").onclick=fit;
mapE.addEventListener("wheel",e=>{e.preventDefault();const r=mapE.getBoundingClientRect();zoom(Math.exp(-e.deltaY*.0015),e.clientX-r.left,e.clientY-r.top)},{passive:false});
const setLayer=(n,quiet)=>{for(const i of LAYERS){const on=i===n;if(on&&!$(i).getAttribute("src"))$(i).src=`img/${i}.jpg`;$(i).classList.toggle("on",on);document.querySelector(`[data-l=${i}]`).setAttribute("aria-pressed",on)}store("layer",n);if(!quiet)ink()};
const layer=()=>document.querySelector("#layers [aria-pressed=true]").dataset.l;
$("layers").onclick=e=>{const b=e.target.closest("button");if(b)setLayer(b.dataset.l)};
const HINT={move:"",pin:"Tap the spot you want to change",area:"Drag a box around the area",draw:"Draw on the map",door:"Tap a wall to add a door. Tap a door to take it out.",wall:"Drag along the line of the wall"};
const setTool=t=>{tool=t;document.querySelectorAll("[data-t]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.t===t));mapE.classList.toggle("mark",t!=="move");$("dbar").classList.toggle("on",t==="door");$("wbar").classList.toggle("on",t==="wall");if((t==="door"||t==="wall")&&layer()!=="inside")setLayer("inside");ink();$("hint").textContent=HINT[t]};
$("tools").onclick=e=>{const b=e.target.closest("button");if(!b)return;if(b.id==="cams"){cams=!cams;b.setAttribute("aria-pressed",cams);draw()}else setTool(b.dataset.t)};
// ---- pointers: pan, pinch, mark ----
const ps=new Map();let start=null,trace=null,pinch=null;
const at=e=>{const r=mapE.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]},inMap=([a,b])=>[(a-v.x)/v.k,(b-v.y)/v.k];
mapE.addEventListener("pointerdown",e=>{if(e.target.closest("button")||e.button>0)return;try{mapE.setPointerCapture(e.pointerId)}catch{}ps.set(e.pointerId,at(e));
  if(ps.size===1){start={p:at(e),x:v.x,y:v.y,far:false};trace=(tool==="area"||tool==="draw"||tool==="wall")?[inMap(at(e))]:null}else{trace=null;pinch=null;start=null;ink()}});
mapE.addEventListener("pointermove",e=>{if(!ps.has(e.pointerId))return;const p=at(e);ps.set(e.pointerId,p);
  if(ps.size===2){const[a,b]=[...ps.values()],d=Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1])),c=[(a[0]+b[0])/2,(a[1]+b[1])/2];if(pinch){v.x+=c[0]-pinch.c[0];v.y+=c[1]-pinch.c[1];zoom(d/pinch.d,...c)}pinch={d,c};return}
  if(!start)return;if(Math.hypot(p[0]-start.p[0],p[1]-start.p[1])>7)start.far=true;
  if(trace){const q=inMap(p);if(tool==="area"||tool==="wall")trace[1]=q;else{const l=trace[trace.length-1];if(Math.hypot(q[0]-l[0],q[1]-l[1])*v.k>4&&trace.length<400)trace.push(q)}ink()}
  else if(start.far){v.x=start.x+p[0]-start.p[0];v.y=start.y+p[1]-start.p[1];clamp();lay()}});
let dw=58;$("dbar").onclick=e=>{const b=e.target.closest("button");if(!b)return;dw=+b.dataset.w;for(const q of $("dbar").children)q.setAttribute("aria-pressed",q===b)};
let wm="wall";$("wbar").onclick=e=>{const b=e.target.closest("button");if(!b)return;wm=b.dataset.m;for(const q of $("wbar").children)q.setAttribute("aria-pressed",q===b)};
const WALL=n=>n.t==="wall"||n.t==="nowall",DOOR=n=>n.t==="door"||n.t==="nodoor"||WALL(n),STYLE={58:"Single door",118:"Double doors",90:"Opening, no door"};
const near=(L,f,x,y,R)=>{let b=null,d=R;for(const q of L){const[a,c]=f(q),s=Math.hypot(a-x,c-y);if(s<d){d=s;b=q}}return b};
const spot=(n,x,y)=>{if(!WALL(n)||n.pts.length<2)return n.pts[0];const[a,b]=n.pts,c=(v,p,q)=>Math.min(Math.max(v,Math.min(p,q)),Math.max(p,q));return[c(x,a[0],b[0]),c(y,a[1],b[1])]};
const planned=()=>notes.filter(n=>n.t==="wall"&&!n.done&&n.pts.length>1).map(n=>n.dir?[1,n.pts[0][0],Math.min(n.pts[0][1],n.pts[1][1]),Math.max(n.pts[0][1],n.pts[1][1])]:[0,n.pts[0][1],Math.min(n.pts[0][0],n.pts[1][0]),Math.max(n.pts[0][0],n.pts[1][0])]);
// a dragged line made straight: it follows the nearer axis, its ends reach to walls close by, and when taking a wall out it lies on that wall
const straight=tr=>{const[a,b]=tr.map(p=>toW(...p)),ax=Math.abs(a[0]-b[0])>=Math.abs(a[1]-b[1])?0:1,R=Math.max(44,14*U/v.k),all=[...PLAN.walls,...planned()];let c=ax?(a[0]+b[0])/2:(a[1]+b[1])/2,p=Math.min(a[ax],b[ax]),q=Math.max(a[ax],b[ax]);
  if(wm==="nowall"){let g=null,d=R*1.6;for(const w of PLAN.walls)if(w[0]===ax&&w[3]>p+10&&w[2]<q-10&&Math.abs(w[1]-c)<d){d=Math.abs(w[1]-c);g=w}if(!g)return null;c=g[1];p=Math.max(p,g[2]);q=Math.min(q,g[3])}
  else{const end=e=>{let g=e,d=R;for(const w of all)if(w[0]!==ax&&w[2]<c+20&&w[3]>c-20&&Math.abs(w[1]-e)<d){d=Math.abs(w[1]-e);g=w[1]}return g};p=end(p);q=end(q);c=Math.round(c/4)*4}
  return q-p<24?null:{dir:ax,pts:ax?[[Math.round(c),p],[Math.round(c),q]]:[[p,Math.round(c)],[q,Math.round(c)]]}};
const doorNote=(x,y)=>near(shown().filter(DOOR),n=>spot(n,x,y),x,y,Math.max(50,16*U/v.k));
const quick=async(n,msg)=>{if(!owner){open({...n,uv:undefined});state("Say why if you like, then send it.");return}const now=new Date().toISOString();n={id:"n"+Date.now().toString(36)+Math.random().toString(36).slice(2,6),num:0,status:"approved",made:now,layer:"inside",pics:[],done:false,...n};merge(n);draw();try{n=await write(n,msg+". ");const b=el("button","ghost","Undo");b.onclick=()=>drop(n,"Undone.");$("state").replaceChildren(msg+". ",b)}catch(x){notes=notes.filter(q=>q.id!==n.id);draw();state("Not saved: "+(x?.message||x),1)}};
const drop=async(n,msg)=>{notes=notes.filter(q=>q.id!==n.id);draw();try{await api("DELETE","/api/notes/"+n.id);state(msg)}catch(x){merge(n);draw();state("Not changed: "+(x?.message||x),1)}};
const tapDoor=(x,y)=>{if(!ready)return;
  const R=Math.max(46,15*U/v.k),old=near(PLAN.doors,d=>d,x,y,R),mine=near(notes.filter(n=>n.t==="door"&&!n.done),n=>n.pts[0],x,y,R);
  if(mine){if(!owner){pick(mine);return}drop(mine,`Door ${mine.num} taken back out.`);return}
  if(old){const m=notes.find(n=>n.t==="nodoor"&&!n.done&&Math.hypot(n.pts[0][0]-old[0],n.pts[0][1]-old[1])<20);m?owner?drop(m,"That door stays."):pick(m):quick({t:"nodoor",dir:old[2],w:old[3],pts:[[old[0],old[1]]],kind:"Remove a door",text:"Remove this door"},"Door marked to be removed");return}
  let b=null,d=Math.max(70,22*U/v.k);for(const[ax,c,p,q]of[...PLAN.walls,...planned()]){const a=ax?y:x,o=ax?x:y,k=Math.min(q-dw/2-4,Math.max(p+dw/2+4,a));if(q-p<dw+8)continue;const s=Math.hypot(a-k,o-c);if(s<d){d=s;b={ax,x:ax?c:k,y:ax?k:c}}}
  if(!b){state("No wall there. Tap right on a wall, or draw the wall first with Walls.",1);return}quick({t:"door",dir:b.ax,w:dw,pts:[[Math.round(b.x),Math.round(b.y)]],kind:"Add a door",text:STYLE[dw]},STYLE[dw]+" added")};
const up=e=>{if(!ps.delete(e.pointerId))return;pinch=null;const s=start,t=trace;start=null;trace=null;if(ps.size)return;if(!s||e.type==="pointercancel"){ink();return}
  if(t&&tool==="wall"){if(!ready){ink();return}
    if(!s.far||t.length<2){const[x,y]=toW(...inMap(s.p)),n=near(notes.filter(q=>WALL(q)&&!q.done),q=>spot(q,x,y),x,y,Math.max(40,14*U/v.k));n?owner?drop(n,`Wall change ${n.num} taken back.`):pick(n):(ink(),state("Drag along the line of the wall."));return}
    const l=straight(t);if(!l){ink();state(wm==="nowall"?"No wall along that line.":"That wall is too short.",1);return}quick({t:wm,...l,w:0,kind:wm==="wall"?"Add a wall":"Remove a wall",text:wm==="wall"?"New wall here":"Take this wall out"},wm==="wall"?"Wall added":"Wall marked to be removed");return}
  if(t){if(s.far&&t.length>1)open({t:tool,pts:t.map(q=>toW(...q))});else ink();return}
  if(tool==="door"&&!s.far){tapDoor(...toW(...inMap(s.p)));return}if(tool==="move"&&!s.far){const n=doorNote(...toW(...inMap(s.p)));if(n){pick(n);return}}if(tool==="pin"&&!s.far)open({t:"pin",pts:[toW(...inMap(s.p))]});else if(!s.far&&!ed){sel=null;draw()}};
mapE.addEventListener("pointerup",up);mapE.addEventListener("pointercancel",up);
// ---- showing notes ----
const WAIT=n=>n.status==="pending",OFF=n=>n.status==="hidden"||n.status==="denied",CLS=n=>(n.done?"done ":"")+(WAIT(n)?"wait ":OFF(n)?"off ":"");
// what a filter lets through. Denied notes: the owner never sees them here (they are on the review page), a visitor only under Yours
const fits=n=>filt==="yours"?!!n.key:n.status==="denied"?false:filt==="all"?true:filt==="wait"?WAIT(n):filt==="hidden"?n.status==="hidden":(filt==="done")===!!n.done;
const shown=()=>{const q=$("find").value.trim().toLowerCase();return notes.filter(n=>fits(n)&&(!q||(n.num+" "+n.text+" "+n.kind+" "+(n.reply||"")).toLowerCase().includes(q)))};
const where=n=>n.t==="area"&&n.pts.length>1?toPx(Math.max(n.pts[0][0],n.pts[1][0]),Math.min(n.pts[0][1],n.pts[1][1])):toPx(...n.pts[0]);
const ink=()=>{const s=$("ink"),N="http://www.w3.org/2000/svg";s.replaceChildren();
  const path=(d,c)=>{const e=document.createElementNS(N,"path");e.setAttribute("d",d);e.setAttribute("class",c);s.append(e)},bar=(x,y,ax,w,c)=>{const[a,b]=toPx(...(ax?[x,y-w/2]:[x-w/2,y])),[p,q]=toPx(...(ax?[x,y+w/2]:[x+w/2,y]));path(`M${a} ${b}L${p} ${q}`,c)};
  const line=(n,c)=>{const[a,b]=toPx(...n.pts[0]),[p,q]=toPx(...n.pts[1]);path(`M${a} ${b}L${p} ${q}`,c)};
  const door=(n,hot)=>{if(WALL(n)){if(n.pts.length<2)return;if(hot)line(n,"ds");line(n,(n.done?"done ":"")+(n.t==="wall"?"wn":"wx"));return}const[x,y]=n.pts[0],D=n.done?"done ":"",ax=n.dir?1:0;if(hot)bar(x,y,ax,n.w+20,"ds");if(n.t==="nodoor"){const[a,b]=toPx(x,y),h=Math.max(13,n.w/7);path(`M${a-h} ${b-h}L${a+h} ${b+h}M${a+h} ${b-h}L${a-h} ${b+h}`,D+"dx");return}
    bar(x,y,ax,n.w,D+"dn");if(n.w===90)return;const l=(n.w===118?59:58)/U;for(const g of n.w===118?[-1,1]:[-1]){const[a,b]=toPx(x,y),hx=ax?a:a+g*n.w/2/U,hy=ax?b+g*n.w/2/U:b;path(ax?`M${hx} ${hy}L${hx+l} ${hy}A${l} ${l} 0 0 ${g<0?1:0} ${hx} ${hy-g*l}Z`:`M${hx} ${hy}L${hx} ${hy+l}A${l} ${l} 0 0 ${g<0?0:1} ${hx-g*l} ${hy}Z`,D+"da")}};
  if(layer()==="inside"||tool==="door"||tool==="wall")for(const[x,y,ax,w,go]of PLAN.doors){bar(x,y,ax,w,"d0");bar(x,y,ax,w-6,go?"d1":"d2")}
  for(const n of[...shown()].sort((a,b)=>WALL(b)-WALL(a)))if(DOOR(n)&&n.photo==null)door(ed&&ed.id===n.id?ed:n,sel===n.id);
  const add=(t,pts,c)=>{let e;if(t==="area"&&pts.length>1){const[a,b]=pts;e=document.createElementNS(N,"rect");e.setAttribute("x",Math.min(a[0],b[0]));e.setAttribute("y",Math.min(a[1],b[1]));e.setAttribute("width",Math.abs(a[0]-b[0]));e.setAttribute("height",Math.abs(a[1]-b[1]))}else if(t==="draw"){e=document.createElementNS(N,"polyline");e.setAttribute("points",pts.map(p=>p.join()).join(" "))}else return;e.setAttribute("class",c);s.append(e)};
  for(const n of shown())if(n.photo==null&&!(ed&&ed.id===n.id))add(n.t,n.pts.map(p=>toPx(...p)),CLS(n)+(sel===n.id?"sel":""));
  if(ed&&ed.photo==null)add(ed.t,ed.pts.map(p=>toPx(...p)),"sel");if(trace&&tool==="wall"){const l=trace.length>1&&straight(trace);if(l)line(l,wm==="wall"?"wn":"wx")}else if(trace)add(tool,trace,"sel")};
const pin=(n,c)=>{const b=el("button","pin "+CLS(n)+c);b.append(el("span",0,n.num||"+"));b.title=n.text||"New note";b.setAttribute("aria-label",`Note ${n.num||"new"}: ${n.text||""}`);b.onclick=()=>{if(n.id)pick(n)};return b};
const draw=()=>{const M=$("marks");M.replaceChildren();
  if(cams)SHOTS.forEach((s,i)=>{if(!s)return;const b=el("button","cam"),k=notes.filter(n=>n.photo===i&&!n.done).length;b.innerHTML='<svg viewBox="0 0 24 24"><path d="M3 8h4l2-3h6l2 3h4v11H3zM12 9.500a3.500 3.500 0 1 0 .01 0z" fill-rule="evenodd"/></svg>';if(k)b.append(el("b",0,k));b.title="In-game picture: "+s[0];b.setAttribute("aria-label",b.title);[b.px,b.py]=toPx(s[1],s[2]);b.onclick=()=>photo(i);M.append(b)});
  for(const n of shown())if(n.photo==null&&!DOOR(n)&&!(ed&&ed.id===n.id)){const b=pin(n,sel===n.id?"sel":"");[b.px,b.py]=where(n);M.append(b)}
  if(ed&&ed.photo==null&&!DOOR(ed)){const b=pin(ed,"sel");[b.px,b.py]=where(ed);M.append(b)}lay();ink();list();if(shot>=0)shotPins()};
const by=n=>n.visitor?", from "+(n.key?"you":n.name||"a visitor"):"",tag=n=>WAIT(n)?owner?"Waiting for your review":"Waiting for approval":n.status==="denied"?"Not going ahead":owner&&n.status==="hidden"?"Only you can see this":"";
const list=()=>{const L=$("list"),S=shown(),A=notes.filter(n=>!OFF(n)),o=A.filter(n=>!n.done).length,top=L.scrollTop;$("count").textContent=A.length?`${o} open, ${A.length-o} done`:"Notes";L.replaceChildren();
  if(!S.length){const d=el("div","empty");if(notes.length&&filt!=="open")d.append(el("p",0,"No notes match this view."));else{const p=el("p");p.append(el("strong",0,"Nothing marked yet."));d.append(p);for(const s of["This is a game map of a school, made for Counter-Strike 2 and Team Fortress 2. Spotted something that should change? Suggest it here.","Choose Pin, Area or Draw, then mark the map and write what should change.","Blue camera circles open pictures from the game. Tap a picture to mark something in it.","Suggestions show up here for everyone once they are approved."])d.append(el("p",0,s))}L.append(d)}
  for(const n of S){const li=el("li",CLS(n).trim()),b=el("button","row"),d=el("div");b.append(el("span","num",n.num),d);d.append(el("div","txt",n.text||"(photo only)"),el("div","meta",n.kind+(n.photo!=null&&SHOTS[n.photo]?", in the picture “"+SHOTS[n.photo][0]+"”":"")+by(n)));const tg=tag(n);if(tg)d.append(el("div","tag",tg));
    if(n.oldpics)d.append(el("div","meta",n.oldpics+(n.oldpics>1?" photos":" photo")+" on the old page"));if(n.pics.length){const p=el("div","pics");n.pics.forEach(a=>{const i=el("img");i.src="/pic/"+a;i.alt="Attached photo";i.loading="lazy";p.append(i)});d.append(p)}if(n.reply)d.append(el("div","reply","Reply: "+n.reply));b.onclick=()=>pick(n);li.append(b);L.append(li)}L.scrollTop=top};
const pick=n=>{sel=n.id;if(n.photo==null&&LAYERS.includes(n.layer)&&n.layer!==layer())setLayer(n.layer);const p=n.pts.map(q=>toPx(...q));centre(p.reduce((a,q)=>a+q[0],0)/p.length,p.reduce((a,q)=>a+q[1],0)/p.length,.5);owner?open({...n,pts:n.pts.map(q=>[...q]),pics:[...n.pics]},true):look(n)};
// a note as visitors see it: to read, and to take back while it waits
const look=n=>{if(ed)take();ed=null;$("form").classList.remove("on");const V=$("view"),a=el("div","acts"),k=el("button","ghost","Back to the list");k.onclick=()=>{sel=null;unlook();draw()};a.append(k);V.replaceChildren(el("h2",0,"Note "+n.num),el("div","txt",n.text),el("div","meta",n.kind+by(n)+(n.done?". Done":"")));const tg=tag(n);if(tg)V.append(el("div","meta",tg));if(n.reply)V.append(el("div","reply","Reply: "+n.reply));
  if(n.pics.length){const p=el("div","pics");for(const x of n.pics){const i=el("img");i.src="/pic/"+x;i.alt="Attached photo";p.append(i)}V.append(p)}if(n.photo!=null&&SHOTS[n.photo]){const b=el("button","ghost","See the marked picture");b.onclick=()=>photo(n.photo);a.append(b)}
  if(n.key&&WAIT(n)){const b=el("button","bad","Take it back");b.onclick=async()=>{b.disabled=true;try{await api("POST","/api/withdraw",{key:n.key});store("keys",(store("keys")||[]).filter(q=>q!==n.key));notes=notes.filter(q=>q.id!==n.id);sel=null;unlook();draw();state(`Suggestion ${n.num} taken back.`)}catch(x){b.disabled=false;state(x.message,1)}};a.append(b)}V.append(a);V.classList.add("on");document.body.classList.add("edit");draw()},unlook=()=>{$("view").classList.remove("on");document.body.classList.remove("edit")};
// ---- editor ----
KINDS.forEach((k,i)=>{const l=el("label"),r=el("input");r.type="radio";r.name="kind";r.value=k;r.checked=!i;l.append(r,el("span",0,k));$("kinds").append(l)});
const open=(n,old)=>{unlook();if(!old){if(ed&&!ed.id){take();n={text:ed.text,kind:ed.kind,pics:ed.pics,...n}}if(n.photo==null)n.layer=layer();sel=null}
  ed=n;ed.pics=ed.pics||[];$("ft").textContent=n.num?"Note "+n.num:owner?"New note":"New suggestion";$("pub").checked=n.status?n.status==="approved":true;$("pubbox").hidden=!owner||WAIT(n);$("save").textContent=n.id?"Save note":owner?"Save note":"Send suggestion";if(!owner)person();$("text").value=n.text||"";document.querySelectorAll("[name=kind]").forEach(r=>r.checked=r.value===(n.kind||KINDS[0]));$("pos").value="";$("posr").textContent="";$("fin").hidden=$("del").hidden=!n.id;$("fin").textContent=n.done?"Open again":"Mark as done";$("kbox").hidden=DOOR(n);$("seen").hidden=n.photo==null||!SHOTS[n.photo];
  $("form").classList.add("on");document.body.classList.add("edit");pics();if(!old){closeShot();setTool("move");if(matchMedia("(pointer:fine)").matches)$("text").focus()}draw();keep();if(!old&&n.photo==null)requestAnimationFrame(()=>{const p=n.pts.map(q=>toPx(...q));centre(p.reduce((a,q)=>a+q[0],0)/p.length,p.reduce((a,q)=>a+q[1],0)/p.length,v.k)})};
const take=()=>{if(!ed)return;ed.text=$("text").value;if(!DOOR(ed))ed.kind=document.querySelector("[name=kind]:checked")?.value||KINDS[0]},keep=()=>{take();if(ed&&!ed.id)store("draft",ed)};
$("form").addEventListener("input",keep);
const shut=()=>{if(ed&&!ed.id)store("draft",null);ed=null;$("form").classList.remove("on");document.body.classList.remove("edit");draw()};
$("cancel").onclick=()=>{sel=null;shut()};$("seen").onclick=()=>{if(ed)photo(ed.photo)};
$("pos").oninput=()=>{const m=$("pos").value.match(/(-?\d+(?:\.\d+)?)[ ,]+(-?\d+(?:\.\d+)?)[ ,]+(-?\d+(?:\.\d+)?)/);if(!m||!ed){$("posr").textContent=$("pos").value?"That does not look like a getpos line.":"";return}ed.t="pin";ed.pts=[[Math.round(+m[1]),Math.round(+m[2])]];delete ed.photo;delete ed.uv;ed.getpos=$("pos").value.slice(0,160);$("seen").hidden=true;$("posr").textContent="Pin moved to that spot.";centre(...toPx(...ed.pts[0]),.5);draw();keep()};
const pics=()=>{const P=$("pics");P.replaceChildren();ed.pics.forEach((a,i)=>{const d=el("div"),g=el("img"),b=el("button",0,"×");b.type="button";b.setAttribute("aria-label","Take this photo off the note");g.src="/pic/"+a;g.alt="Attached photo";b.onclick=()=>{ed.pics.splice(i,1);pics();keep()};d.append(g,b);P.append(d)})};
$("file").onchange=async()=>{const n=ed;for(const f of[...$("file").files]){if(!owner||!n){state("Photos can't be added in this view.",1);break}state("Adding "+f.name+"…");try{const im=await createImageBitmap(f),k=Math.min(1,1800/Math.max(im.width,im.height)),c=document.createElement("canvas");c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);c.getContext("2d").drawImage(im,0,0,c.width,c.height);const b=await new Promise(r=>c.toBlob(r,"image/jpeg",.85)),a=await api("POST","/api/pics",b);n.pics.push(a.id);if(ed===n){pics();keep()}state("Photo added. Save the note to keep it.")}catch(x){state("Could not add that photo: "+(x?.message||x),1)}}$("file").value=""};
const api=async(m,u,b)=>{let r,j={};try{r=await fetch(u,{method:m,body:b instanceof Blob?b:b&&JSON.stringify(b),headers:b&&!(b instanceof Blob)?{"content-type":"application/json"}:{}})}catch{throw Error("no connection. Please try again.")}if(r.status===204)return null;try{j=await r.json()}catch{}if(!r.ok)throw Error(j.error||"something went wrong. Please try again.");return j};
const write=async(n,msg)=>{const s=await api("PUT","/api/notes/"+n.id,n);merge(s);draw();state(msg.replace("Note 0","Note "+s.num));return s};
// ---- sending a suggestion ----
let tsId=null;const person=()=>{if(!check||tsId!=null)return;tsId=-1;window.tsReady=()=>{tsId=turnstile.render("#ts",{sitekey:check,action:"suggest"})};const s=document.createElement("script");s.src="https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=tsReady";s.onerror=()=>{tsId=null};document.head.append(s)};
const send=async n=>{let token="";if(check){token=window.turnstile&&typeof tsId==="string"?turnstile.getResponse(tsId):"";if(!token)throw Error("the check that you are a person has not finished. Wait a moment, then send again.")}
  try{const r=await api("POST","/api/suggest",{note:n,name:$("name").value,website:$("website").value,token});store("name",$("name").value.trim()||null);if(!r.key)return;store("keys",[r.key,...(store("keys")||[])].slice(0,50));merge({...n,id:r.id,num:r.num,key:r.key,status:"pending",visitor:true,done:false,reply:"",pics:[]});filters();state(`Thank you. Suggestion ${r.num} is waiting for approval.`)}finally{if(check&&window.turnstile&&typeof tsId==="string")turnstile.reset(tsId)}};
const merge=n=>{notes=[...notes.filter(q=>q.id!==n.id),n].sort((a,b)=>b.num-a.num)};
$("form").onsubmit=async e=>{e.preventDefault();if(busy||!ed)return;take();if(!ed.text.trim()&&!ed.pics.length){state("Write a few words first.",1);$("text").focus();return}busy=true;$("save").disabled=true;const now=new Date().toISOString(),n={...ed,id:ed.id||"n"+Date.now().toString(36)+Math.random().toString(36).slice(2,6),num:ed.num||0,made:ed.made||now};if(owner&&!WAIT(n))n.status=$("pub").checked?"approved":"hidden";
  try{if(owner){await write(n,`Note ${n.num} saved.`);sel=n.id}else{await send({...ed});sel=null}store("draft",null);shut()}catch(x){state("Not saved: "+(x?.message||x),1)}busy=false;$("save").disabled=false};
$("fin").onclick=async()=>{if(busy)return;busy=true;take();const n={...ed,done:!ed.done};try{await write(n,n.done?`Note ${n.num} marked as done.`:`Note ${n.num} opened again.`);sel=null;shut()}catch(x){state("Not saved: "+(x?.message||x),1)}busy=false};
$("del").onclick=async()=>{const n=notes.find(q=>q.id===ed?.id);if(!n||busy)return;busy=true;try{await api("DELETE","/api/notes/"+n.id);notes=notes.filter(q=>q.id!==n.id);sel=null;shut();state(`Note ${n.num} deleted. `);const b=el("button","ghost","Undo");b.onclick=async()=>{try{await write(n,`Note ${n.num} brought back.`)}catch(x){state("Could not undo: "+(x?.message||x),1)}};$("state").append(b)}catch(x){state("Not deleted: "+(x?.message||x),1)}busy=false};
$("find").oninput=draw;$("show").onchange=e=>{filt=e.target.value;draw()};
$("copy").onclick=async()=>{const s=[...notes].reverse().map(n=>`${n.num}. [${n.done?"done":"open"}] ${n.kind}: ${n.text}\n   at ${DOOR(n)?n.t+" "+n.pts.map(p=>p.join(",")).join(" to "):n.photo!=null?"picture "+SHOTS[n.photo]?.[0]:n.t+" "+n.pts.slice(0,2).map(p=>p.join(",")).join(" to ")}`).join("\n");try{await navigator.clipboard.writeText(s||"No notes yet");state("Copied as text.")}catch{state("This browser did not allow copying.",1)}};
// ---- in-game pictures ----
const shotPins=()=>{const S=$("sm");S.replaceChildren();const a=notes.filter(n=>n.photo===shot&&n.uv&&!(ed&&ed.id===n.id));if(ed&&ed.photo===shot&&ed.uv)a.push(ed);for(const n of a){const b=pin(n,ed===n||sel===n.id?"sel":"");b.style.left=n.uv[0]*100+"%";b.style.top=n.uv[1]*100+"%";b.onclick=e=>{e.stopPropagation();closeShot();if(n!==ed&&n.id)pick(n)};S.append(b)}};
const photo=(i,d=1)=>{shot=(i+SHOTS.length)%SHOTS.length;while(!SHOTS[shot])shot=(shot+d+SHOTS.length)%SHOTS.length;$("st").textContent=SHOTS[shot][0];$("si").src=`shots/${String(shot).padStart(2,"0")}.jpg`;$("si").alt="In-game picture: "+SHOTS[shot][0];$("shot").classList.add("on");shotPins();$("sx").focus()},closeShot=()=>{shot=-1;$("shot").classList.remove("on")};
$("sx").onclick=closeShot;$("pv").onclick=()=>photo(shot-1,-1);$("nx").onclick=()=>photo(shot+1);
$("pic").onclick=e=>{const r=$("si").getBoundingClientRect();if(!$("si").naturalWidth||!r.height)return;const uv=[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height].map(q=>Math.round(Math.min(1,Math.max(0,q))*1000)/1000),s=SHOTS[shot];open({t:"photo",photo:shot,uv,pts:[[s[1],s[2]]]})};
addEventListener("keydown",e=>{if(shot>=0){if(e.key==="Escape")closeShot();if(e.key==="ArrowLeft")photo(shot-1,-1);if(e.key==="ArrowRight")photo(shot+1)}else if(e.key==="Escape"){ed?$("cancel").click():$("view").classList.contains("on")?(sel=null,unlook(),draw()):setTool("move")}});
// ---- start ----
const ro=new ResizeObserver(()=>{if(!mapE.clientWidth)return;if(!sized||Math.abs(v.k-sized)<1e-6&&!ed){fit();sized=v.k}else{clamp();lay()}});ro.observe(mapE);
setLayer(LAYERS.includes(store("layer"))?store("layer"):"roofs",true);draw();
const filters=()=>{const F=[["open","Open"],["done","Done"],["all","All"],...(owner?[["wait","Waiting"],["hidden","Hidden"]]:(store("keys")||[]).length?[["yours","Yours"]]:[])];if(!F.some(f=>f[0]===filt))filt="open";$("show").replaceChildren(...F.map(([k,t])=>{const l=el("label"),r=el("input");r.type="radio";r.name="sh";r.value=k;r.checked=k===filt;l.append(r,el("span",0,t));return l}))};
const load=async()=>{const r=await api("GET","/api/notes?rev="+rev);if(!r)return;owner=r.owner;check=r.check;let L=r.notes;const keys=store("keys")||[];if(!owner&&keys.length){const m=(await api("POST","/api/mine",{keys})).notes;store("keys",m.map(n=>n.key));const h=new Set(m.map(n=>n.id));L=[...L.filter(n=>!h.has(n.id)),...m]}
  rev=r.rev;notes=L.sort((a,b)=>b.num-a.num);$("who").hidden=owner;$("picbox").hidden=!owner;$("copy").hidden=!owner;$("rev").hidden=!owner;const w=notes.filter(WAIT).length;if(owner)$("rev").textContent=w?`Review (${w})`:"Review";filters();draw()};
const jump=()=>{const n=notes.find(q=>"#note-"+q.id===location.hash);if(n){if(!fits(n)){filt="all";filters()}pick(n);history.replaceState(null,"",location.pathname)}};
const boot=async()=>{try{await load();ready=true;state(owner?"Signed in. Your notes save to this site.":"");jump();const d=store("draft");if(d?.pts?.length&&!d.id&&!ed)open(d,true)}catch(x){state("Could not load the notes: "+x.message,1);setTimeout(boot,15000)}};
const again=()=>{if(ready&&!document.hidden&&!busy)load().catch(()=>{})};setInterval(again,60000);addEventListener("visibilitychange",again);addEventListener("hashchange",jump);
$("upd").textContent=window.MAPDATA.updated;$("name").value=store("name")||"";filters();boot();
}
