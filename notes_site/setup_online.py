"""Puts the notes site online, once. Started by put_notes_site_online.bat; safe to start again if it stopped half way. The owner signs in to Cloudflare and chooses the password here."""
import getpass, json, os, re, secrets, subprocess, sys, webbrowser
S=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); C=f"{S}/wrangler.jsonc"; ON=f"{S}/private/online.json"; PY=sys.executable
def W(*a,ask=False,feed=None,must=True):    # ask: the person answers wrangler's own questions
    r=subprocess.run(["node",f"{S}/node_modules/wrangler/bin/wrangler.js",*a],cwd=S,text=True,encoding="utf8",errors="replace",**({} if ask else dict(stdout=subprocess.PIPE,stderr=subprocess.STDOUT,**(dict(input=feed) if feed is not None else dict(stdin=subprocess.DEVNULL)))))
    if r.returncode and must: sys.exit("\nSTOPPED: "+" ".join(a[:3])+" did not work.\n"+(r.stdout or "")[-1500:]+"\nNothing is lost: fix this and start again, or show it to Claude.")
    return r.stdout or ""
def config(a,b):
    t=open(C,encoding="utf8").read(); n=re.sub(a,b,t,count=1); n!=t or re.search(a,t) or sys.exit("STOPPED: wrangler.jsonc looks different than expected"); open(C,"w",encoding="utf8",newline="\n").write(n)
def main():
    print("1 of 5  Cloudflare sign-in")
    if "not authenticated" in W("whoami",must=False).lower(): print("        Your browser opens. Sign in, and allow access."); W("login",ask=True)
    if "not authenticated" in W("whoami",must=False).lower(): sys.exit("STOPPED: not signed in to Cloudflare.")
    print("2 of 5  Your password for the review page. Choose a new one, at least 12 characters. Nothing shows while you type.")
    while True:
        p=getpass.getpass("        Password: ")
        if len(p)<12: print("        Too short, 12 or more please."); continue
        if getpass.getpass("        Again:    ")==p: break
        print("        Those two were different, try again.")
    print("3 of 5  Database")
    find=lambda:next((d["uuid"] for d in json.loads((re.search(r"\[.*\]",W("d1","list","--json"),re.S) or ["[]"])[0]) if d["name"]=="school-notes"),None)
    i=find()
    if not i: W("d1","create","school-notes","--location","oc"); i=find() or sys.exit("STOPPED: the database was not made.")
    config(r'"database_id": "[^"]*"',f'"database_id": "{i}"'); W("d1","migrations","apply","school-notes","--remote")
    print("4 of 5  Uploading the site. If it asks for a workers.dev name: everyone sees it in the address, so don't use your real name."); W("deploy",ask=True)
    u=re.search(r"https://[\w.-]+\.workers\.dev",W("deploy")); u=u[0] if u else sys.exit("STOPPED: no address in the upload's answer.")
    print("5 of 5  Bot check and secrets"); k=json.load(open(ON))["sync_key"] if os.path.exists(ON) else secrets.token_hex(24); ts=None
    if not re.search(r'"TURNSTILE_SITE_KEY": "[^"]+"',open(C,encoding="utf8").read()):
        m=re.search(r"\{.*\}",W("turnstile","widget","create","school-notes","--domain",u[8:],"--mode","managed","--json",must=False),re.S)
        try: j=json.loads(m[0]); ts=(j["sitekey"],j["secret"])
        except (TypeError,KeyError,ValueError): print("        The bot check could not be made. The site works without it (hourly limits and your review still hold). Tell Claude.")
    W("secret","bulk",feed=json.dumps({"OWNER_PASSWORD":p,"SYNC_KEY":k,**({"TURNSTILE_SECRET":ts[1]} if ts else {})}))
    if ts: config(r'"TURNSTILE_SITE_KEY": "[^"]*"',f'"TURNSTILE_SITE_KEY": "{ts[0]}"')
    W("deploy"); os.makedirs(f"{S}/private",exist_ok=True); json.dump({"url":u,"sync_key":k},open(ON,"w"))
    print(f"\nONLINE:  {u}\nReview:  {u}/review"); webbrowser.open(u+"/review")
if __name__=="__main__": main()
