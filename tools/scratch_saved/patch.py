"""patch(file, [(old,new),...]): exact replacements that respect the file's line endings; each old must occur once"""
def patch(p,pairs):
    s=open(p,newline="",encoding="utf8").read(); crlf="\r\n" in s
    for a,b in pairs:
        if crlf: a,b=a.replace("\r\n","\n").replace("\n","\r\n"),b.replace("\r\n","\n").replace("\n","\r\n")
        assert s.count(a)==1,(p,s.count(a),a[:70]); s=s.replace(a,b)
    open(p,"w",newline="",encoding="utf8").write(s); print("patched",p,len(pairs))
