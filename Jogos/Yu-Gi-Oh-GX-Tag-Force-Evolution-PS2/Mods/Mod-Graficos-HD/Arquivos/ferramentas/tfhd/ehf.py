"""leitor das animacoes EHF (PSP e PS2): quadro -> lista (textura, vertices(x,y,u,v), prim)"""
import struct,numpy as np
U=struct.unpack_from
class Ehf:
    def __init__(s,d,ps2):
        s.d=d; s.ps2=ps2
        s.movie,s._,s.inst,s.isz,s.cmds,s.csz,s.chars,s.x,s.tex,s.tsz=U('<10i',d,16)
        s.frames=U('<i',d,s.movie)[0]; s.bounds=U('<4i',d,s.movie+16)
    def meshes(s,c):
        d=s.d; off=c; _,x,y,sc=U('<i3f',d,c); o4,o5,o6=U('<3i',d,c+16); r=[]
        for m in range(c+o4,c+o4+o5,24):
            col,al,vt,tx,vo,pr=U('<6I',d,m); r.append((tx,vt,vo,pr,c+o6+vo,col,al))
        return (x,y,sc),r
    def track(s,c,t,f):
        d=s.d; typ=U('<i',d,c)[0]; tb=c+U('<i',d,c+{0:32,1:12,3:16}[typ])[0]; k=tb+U('<i',d,tb+4*t)[0]
        m=np.array(U('<6f',d,k)); ps,ss,rs=U('<3f',d,k+24); fl,n,sz=U('<3H',d,k+36)
        alpha=1.
        if n:
            q=k+44; f0=0
            ks=[U('<H',d,q+sz*i)[0] for i in range(n)]; i=max([j for j in range(n) if ks[j]<=f] or [0]); q+=sz*i+2
            if fl&1: a,b=U('<2h',d,q); m[4]+=a*ps; m[5]+=b*ps; q+=4
            if fl&2: a,b=U('<2h',d,q); m[0]+=a*ss; m[3]+=b*ss; q+=4
            if fl&4: a,b=U('<2h',d,q); m[1]+=a*rs; m[2]+=b*rs; q+=4
            if fl&8: alpha=U('<b',d,q+3)[0]/127
        return m,alpha
    def quadros(s):
        """simula a linha do tempo da raiz; devolve por quadro {depth:(chr,track,inicio)} """
        return s._tl(s.cmds,s.csz,s.frames)
    def _tl(s,o,sz,nf):
        L={}; out=[]; w=0; e=o+sz
        for f in range(nf):
            if w>0: w-=1
            else:
                while o<e:
                    ch,t,dp,cl,wt=U('<i4H',s.d,o); o+=12
                    if ch==-1:
                        if dp!=0xffff: L.pop(dp,None)
                    else: L[dp]=(s.chars+ch*16,t,f)
                    if wt: w=wt-1; break
            out.append(dict(L))
        return out
    def desenha(s,L,f,M=np.eye(3)):
        r=[]
        for dp in sorted(L):
            c,t,st=L[dp]; m,al=s.track(c,t,f-st); A=M@np.array([[m[0],m[2],m[4]],[m[1],m[3],m[5]],[0,0,1]])
            ty=U('<i',s.d,c)[0]
            if ty==3:
                nf,o,z=U('<3i',s.d,c+4); q=s._tl(c+o,z,nf); g=(f-st)%nf; r+=s.desenha(q[g],g,A)
            elif ty==0:
                (x,y,sc),ms=s.meshes(c)
                for me in ms: r.append((me,A@np.array([[sc,0,x],[0,sc,y],[0,0,1]]),dp,al))
        return r
