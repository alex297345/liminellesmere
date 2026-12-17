import ast,sys
t=open("make_school_props.py",encoding="utf8").read(); a=t.index("# ==== area 6"); k=t.index(sys.argv[1])
def fn(q,base): return [ast.get_source_segment(q,n) for n in ast.parse(q).body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef)) or base and isinstance(n,ast.Assign) and n.lineno<40]
open("C:/Users/alex2/tf2-mapping/tools/scratch_saved/part_out.py","w",encoding="utf8").write("\n".join(fn(t[:a],1)+fn(t[a:k],0))+"\n"+t[k:])
