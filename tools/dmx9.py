"""Minimal reader for Source 2 binary DMX (encoding version 9), as used by CS2 .vmap files."""
import struct

class El(dict):
    __slots__ = ("type", "name", "idx")
    def __hash__(self): return id(self)
    def __eq__(self, o): return self is o

def load(path):
    d = open(path, "rb").read()
    p = d.index(b"\n") + 1
    if b"binary 9" not in d[:p]: raise ValueError("not binary 9 DMX: %r" % d[:p])
    if d[p] == 0: p += 1
    def i32():
        nonlocal p
        v = struct.unpack_from("<i", d, p)[0]; p += 4; return v
    def cstr():
        nonlocal p
        e = d.index(b"\0", p); s = d[p:e].decode("utf8", "replace"); p = e + 1; return s
    FM = {2:"i",3:"f",4:"?",7:"i",8:"4B",9:"2f",10:"3f",11:"4f",12:"3f",13:"4f",14:"16f",15:"Q",16:"B"}
    strings, els = [], []
    def scalar(t, inline):
        nonlocal p
        if t == 1:
            k = i32()
            if k == -1: return None
            if k == -2: return cstr()
            return els[k]
        if t == 5: return cstr() if inline else strings[i32()]
        if t == 6:
            n = i32(); v = d[p:p+n]; p += n; return v
        f = "<" + FM[t]; v = struct.unpack_from(f, d, p); p += struct.calcsize(f)
        return v[0] if len(v) == 1 else v
    def value(t, inline):
        nonlocal p
        if t > 32:
            t -= 32; n = i32()
            if t in (2, 3, 7, 9, 10, 11, 12, 13):
                w = len(FM[t]) == 2 and int(FM[t][0]) or 1; c = FM[t][-1]
                v = struct.unpack_from("<%d%s" % (n*w, c), d, p); p += 4*n*w
                return list(v) if w == 1 else [v[i:i+w] for i in range(0, n*w, w)]
            return [scalar(t, True) for _ in range(n)]
        return scalar(t, inline)
    for _ in range(i32()):                       # prefix attributes
        for _ in range(i32()):
            cstr(); t = d[p]; p += 1; value(t, True)
    strings.extend(cstr() for _ in range(i32()))
    n = i32()
    for i in range(n):
        e = El(); e.type = strings[i32()]; e.name = strings[i32()]; p += 16; e.idx = i; els.append(e)
    for e in els:
        for _ in range(i32()):
            k = strings[i32()]; t = d[p]; p += 1; e[k] = value(t, False)
    if p != len(d): print("warning: %d trailing bytes" % (len(d)-p))
    return els
