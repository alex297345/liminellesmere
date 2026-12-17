"""index.html -> test.html with a stand-in for the page's database, for trying it locally"""
t=open("index.html",encoding="utf8").read(); m='''<script>{const S=new Map();let L=[];const snap=()=>({docs:[...S].map(([id,d])=>({id,data:()=>d}))}),go=()=>L.forEach(f=>f(snap()));
window.__S=S;window.claude={use:async n=>n==="db"?{doc:p=>({set:async d=>{S.set(p.split("/")[1],JSON.parse(JSON.stringify(d)));go()},delete:async()=>{S.delete(p.split("/")[1]);go()}}),collection:()=>({onSnapshot:f=>{L.push(f);f(snap())}})}:null}}</script>'''
i=t.rindex("<script>{"); open("test.html","w",encoding="utf8").write(t[:i]+m+t[i:])
