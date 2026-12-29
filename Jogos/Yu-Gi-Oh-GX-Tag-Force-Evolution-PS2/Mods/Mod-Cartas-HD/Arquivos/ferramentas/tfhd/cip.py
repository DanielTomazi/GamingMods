import struct,numpy as np
sw=np.arange(256); sw=(sw&~0x18)|((sw&8)<<1)|((sw&16)>>1)
class Cip:
    def __init__(s,d):
        s.d=d; s.a,s.b=struct.unpack_from('<2I',d,0x14); s.t,s.n=struct.unpack_from('<2I',d,0x1c)
        s.o={}
        for i in range(s.b-s.a+1):
            c,=struct.unpack_from('<I',d,s.t+8*i)
            if c==0: continue
            if c>>31:
                q=c&0x7fffffff; v=0
                while 1:
                    x,=struct.unpack_from('<I',d,q); s.o[(s.a+i,v)]=(x&0x7fffffff)*128; v+=1; q+=8
                    if x>>31: break
            else: s.o[(s.a+i,0)]=c*128
    def raw(s,k): o=s.o[k]; return s.d[o:o+s.n*128]
def rgba(rec,w,h,zera=True):
    P=np.frombuffer(rec,'u1',1024,128).reshape(256,4)[sw]
    b=rec[1232:1232+w*h].ljust(w*h,b'\0'); return P[np.frombuffer(b,'u1').reshape(h,w)]
