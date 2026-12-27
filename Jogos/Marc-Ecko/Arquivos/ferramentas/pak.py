import struct,re
def chain(b):
    # primeiro recurso: cabecalho cujo 2o int == propria posicao+? e que encadeia
    def ok(o):
        if o+24>len(b): return None
        t,se,tot,sz,z,nl=struct.unpack_from('<6I',b,o)
        if se!=o or not(0<nl<200) or sz>tot or o+tot>len(b)+16: return None
        n=b[o+24:o+24+nl]
        if not re.fullmatch(rb'[\x20-\x7e]+\x00?',n): return None
        return t,se,tot,sz,z,nl,n.rstrip(b'\0').decode()
    o=0; out=[]
    while o<len(b)-24:
        r=ok(o)
        if r: out.append(r); o+=r[2]
        else: o+=1
    return out
