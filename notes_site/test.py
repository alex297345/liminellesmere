"""python test.py   tries the server on this computer (npx wrangler dev must run, with its test database). Tidies up after itself."""
import http.client, json, os, re, subprocess, sys
subprocess.run("npx wrangler d1 execute school-notes --local --command \"DELETE FROM hits\"",shell=True,cwd=os.path.dirname(os.path.abspath(__file__)),capture_output=True)   # the hourly limits start fresh
V=dict(re.findall(r'^(\w+)="(.*)"',open(__file__.replace("test.py",".dev.vars")).read(),re.M)); bad=0
def call(m,p,b=None,h=None,origin="http://127.0.0.1:8787",raw=None):
    c=http.client.HTTPConnection("127.0.0.1",8787,timeout=30); H={"content-type":"application/json",**({"origin":origin} if origin else {}),**(h or {})}
    c.request(m,p,raw if raw is not None else None if b is None else json.dumps(b),H); r=c.getresponse(); d=r.read()
    try: j=json.loads(d)
    except ValueError: j=d
    return r.status,j,dict((k.lower(),v) for k,v in r.getheaders())
def ok(n,c,x=""):
    global bad; print("OK  " if c else "FAIL",n,"" if c else x); bad+=not c
T={"authorization":"Bearer "+V["SYNC_KEY"]}; N=lambda **k:{"t":"pin","pts":[[100,-200]],"text":"Test wish","kind":"Wrong place","layer":"roofs",**k}; ids=lambda h=None:{n["id"]:n for n in call("GET","/api/notes",h=h)[1]["notes"]}
s,a,_=call("POST","/api/suggest",{"note":N(text="<img src=x onerror=alert(1)> hi\u202e",pics=["a"*32],getpos="x",status="approved",done=True,reply="x"),"name":" Bob\n\x07 "}); ok("suggest",s==200 and a.get("key"),a); i=a["id"]
ok("not public before approval",i not in ids()); m=call("POST","/api/mine",{"keys":[a["key"],"nope"]})[1]["notes"]; ok("sender sees it",[n["id"] for n in m]==[i]); o=ids(T)[i]
ok("visitor can't set status, done, reply, photos",(o["status"],o["done"],o["reply"],o["pics"],"getpos" in o)==("pending",False,"",[],False),o); ok("name and text tidied",o["name"]=="Bob" and "\u202e" not in o["text"],o)
for n,m2,p,b in[("approve","PATCH","/api/notes/"+i,{"status":"approved"}),("edit","PUT","/api/notes/"+i,N()),("delete","DELETE","/api/notes/"+i,None),("photo upload","POST","/api/pics",{})]:
    s=call(m2,p,b)[0]; ok(f"visitor can't {n}",s==403,s); s=call(m2,p,b,h={"authorization":"Bearer wrong"})[0]; ok(f"wrong key can't {n}",s==403,s); s=call(m2,p,b,h={"cookie":"__Host-owner=9999999999999."+"0"*64})[0]; ok(f"made-up cookie can't {n}",s==403,s)
ok("other site refused",call("POST","/api/suggest",{"note":N()},origin="https://evil.example")[0]==403); ok("no origin refused",call("POST","/api/suggest",{"note":N()},origin=None)[0]==403)
for n,q in[("off the map",N(pts=[[99999,0]])),("no spot",N(pts=[])),("too many points",N(t="draw",pts=[[0,0]]*401)),("empty text",N(text="  ")),("odd type",N(t="x")),("odd game",N(game="doom")),("text as number spot",N(pts=[["1","2"]])),("bad picture spot",N(t="photo",photo=3,uv=[2,0]))]:
    s=call("POST","/api/suggest",{"note":q})[0]; ok("refused: "+n,s==400,s)
ok("too big refused",call("POST","/api/suggest",raw="x"*70000)[0]==413); ok("not json refused",call("POST","/api/suggest",raw="[1")[0]==400)
b4=len(ids(T)); ok("bot field swallowed",call("POST","/api/suggest",{"note":N(),"website":"x"})[0]==200 and len(ids(T))==b4)
s,r,_=call("PATCH","/api/notes/"+i,{"status":"approved","reply":" Good idea "},T); ok("owner approves",s==200 and ids()[i]["reply"]=="Good idea",r); ok("can't take back once approved",call("POST","/api/withdraw",{"key":a["key"]})[0]==409)
rv=call("GET","/api/notes")[1]["rev"]; ok("nothing new: 204",call("GET","/api/notes?rev="+rv)[0]==204); call("PATCH","/api/notes/"+i,{"status":"denied"},T); ok("denied: gone from public",i not in ids()); ok("change noticed",call("GET","/api/notes?rev="+rv)[0]==200)
s,c,_=call("POST","/api/suggest",{"note":N()}); ok("take back while waiting",call("POST","/api/withdraw",{"key":c["key"]})[0]==200 and c["id"] not in ids(T)); ok("number not used twice",c["num"]==a["num"]+1)
J=b"\xff\xd8"+b"0"*700000; s,p,_=call("POST","/api/pics",raw=J,h=T); pid=p.get("id","") if s==200 else ""; ok("owner photo",s==200,p); ok("photo private until shown",call("GET","/pic/"+pid)[0]==404)
call("PUT","/api/notes/ntestowner1",N(pics=[pid],status="hidden",getpos="setpos 1 2 3"),T); ok("hidden note and photo stay private","ntestowner1" not in ids() and call("GET","/pic/"+pid)[0]==404)
call("PUT","/api/notes/ntestowner1",N(pics=[pid]),T); ok("keeps hidden on edit","ntestowner1" not in ids()); call("PATCH","/api/notes/ntestowner1",{"status":"approved"},T); n=ids().get("ntestowner1"); g=call("GET","/pic/"+pid); ok("shown: note and photo public",n and g[0]==200 and g[1]==J)
G=[(call("PUT","/api/notes/ntestgame",N(game=k),T),ids(T)["ntestgame"])[1] for k in("koth","")]; ok("game kept, both games left out",G[0].get("game")=="koth" and "game" not in G[1],G); call("DELETE","/api/notes/ntestgame",h=T); ok("not a photo refused",call("POST","/api/pics",raw=b"<html>",h=T)[0]==415)
s,_,_=call("POST","/api/login",{"password":"wrong"}); ok("wrong password",s==403); s,_,h=call("POST","/api/login",{"password":V["OWNER_PASSWORD"]}); ck=h.get("set-cookie",""); ok("sign in",s==200 and all(x in ck for x in("HttpOnly","Secure","SameSite=Strict")),ck)
C={"cookie":ck.split(";")[0]}; ok("cookie works",call("GET","/api/notes",h=C)[1]["owner"]); ok("cookie from another site refused",call("PATCH","/api/notes/"+i,{"status":"approved"},C,origin="https://evil.example")[0]==403)
for k in range(12): s=call("POST","/api/login",{"password":"x"})[0]
ok("password guessing is stopped",s==429,s); ok("even the right one then waits",call("POST","/api/login",{"password":V["OWNER_PASSWORD"]})[0]==429)
got=[]
for k in range(16):
    s,r,_=call("POST","/api/suggest",{"note":N()}); got.append(s)
ok("flood of suggestions is stopped",got[-1]==429,got); s,_,h=call("GET","/"); ok("page with security headers",s==200 and "script-src 'self'" in h.get("content-security-policy",""),h); ok("review page",call("GET","/review")[0]==200)
for p in("/.dev.vars","/wrangler.jsonc","/src/worker.js","/private/old_notes.jsonl"): s,d,_=call("GET",p); ok("not served: "+p,s==404,s)
for q in list(ids(T).values()):
    if q["text"] in("Test wish",) or q["id"]==i: call("DELETE","/api/notes/"+q["id"],h=T)
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bad>0)
