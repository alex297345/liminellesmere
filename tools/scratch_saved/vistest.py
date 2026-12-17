"""time the visibility step with different hint types on a throwaway copy:  python vistest.py low_type high_type seconds"""
import sys,os,subprocess,time,re,glob; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools"); from vmapedit import *; from paths import *
a,b,lim=sys.argv[1],sys.argv[2],float(sys.argv[3]); M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); H=[e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="visibility_hint"]; H[0]["entity_properties"]["hintType"]=a; H[1]["entity_properties"]["hintType"]=b
f=f"{CS_CONTENT}/maps/zz_vistest.vmap"; M.save(f); log=f"C:/Users/alex2/AppData/Local/Temp/claude/s/408202414069/scratchpad/vis_{a}_{b}.log"; t=time.time()
p=subprocess.Popen([RC,"-nop4","-threads","20","-fshallow","-maxtextureres","256","-quiet","-unbufferedio","-noassert","-i",f,"-world","-vis","-phys","-entities"],stdout=open(log,"w"),stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
try: p.wait(lim); print("done",p.returncode)
except subprocess.TimeoutExpired: p.kill(); print("stopped at the limit")
L=open(log,errors="replace").read(); print(a,b,"%.0f s"%(time.time()-t)); print("\n".join(l[:140] for l in L.splitlines() if re.search(r"took [\d.]+ s|Merged to|clusters generated|complete in|Visibility|pre-merged to|LOS Scan|compiled,",l)))
