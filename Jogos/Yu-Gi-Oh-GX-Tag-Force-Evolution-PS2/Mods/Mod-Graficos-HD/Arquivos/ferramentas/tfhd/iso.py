"""indice de arquivos de uma ISO"""
import struct,sys
def arvore(p):
    f=open(p,'rb'); f.seek(16*2048); v=f.read(2048)
    out={}
    def rec(l,t,b):
        f.seek(l*2048); d=f.read(t); i=0
        while i<t:
            n=d[i]
            if n==0:
                i=(i//2048+1)*2048; continue
            a,=struct.unpack_from('<I',d,i+2); s,=struct.unpack_from('<I',d,i+10); fl=d[i+25]; nm=d[i+33:i+33+d[i+32]]
            if nm not in(b'\0',b'\1'):
                nm=nm.decode('latin1').split(';')[0]
                if fl&2: rec(a,s,b+nm+'/')
                else: out[b+nm]=(a,s)
            i+=n
    a,=struct.unpack_from('<I',v,158); s,=struct.unpack_from('<I',v,166); rec(a,s,''); return out
