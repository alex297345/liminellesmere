"""puts shots.json and plan.json into src.html -> index.html (then publish index.html, img/ and shots/)"""
t=open("src.html",encoding="utf8").read(); assert t.count("/*SHOTS*/[]")==1; open("index.html","w",encoding="utf8",newline="\n").write(t.replace("/*SHOTS*/[]",open("shots.json").read()).replace("/*PLAN*/{doors:[],walls:[]}",open("plan.json").read()))
