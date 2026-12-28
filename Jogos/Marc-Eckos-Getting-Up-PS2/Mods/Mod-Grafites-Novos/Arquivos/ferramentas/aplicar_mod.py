"""Aplica o mod Grafites Novos (Marc Ecko's Getting Up, PS2, SLUS-21032).

Uso: python aplicar_mod.py "original.iso" "saida.iso"
A ISO original so e lida. O resultado vai para o arquivo de saida, que nao pode existir ainda."""
import sys,os,re,struct,shutil,glob,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pak import chain
from hdr import parse,build
if len(sys.argv)!=3: sys.exit(__doc__)
src,dst=sys.argv[1:3]; tex=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','texturas')
if os.path.exists(dst): sys.exit('O arquivo de saida ja existe: '+dst)
assert os.path.abspath(src).lower()!=os.path.abspath(dst).lower()
SEC=2048; B0=6118*SEC; B1=949774*SEC; L1=261718016; HL,HS=6026,188037
#  nome, largura/altura no blackbook, largura/altura no mundo
AER=[('FF_AerosolZ01_01',72,72,48,48),('FF_AerosolZ01_02',72,72,48,48),('FF_AerosolZ01_03',96,48,60,32),('FF_AerosolZ01_04',72,72,50,50),('FF_AerosolZ01_05',96,48,60,32),('FF_AerosolZ01_06',96,48,60,32),('FF_AerosolZ01_07',96,48,58,30),('FF_AerosolZ01_08',72,72,50,50)]
POS=[(f'FF_PosterZ01_0{i}',72,90,30,40) for i in(1,2,3,4)]
PC=json.load(open(os.path.join(tex,'..','pieces.json'))) # nome -> 4 cores de escorrido
DIM={'AT':(4,2,'false'),'AW':(4,2,'true'),'AM':(4,2,'true'),'RU':(6,3,'false'),'WP':(4,2,'false')}
TIPO={'am':0,'ru':1,'at':2,'wp':3,'aw':4}
UNLOCK=3 # StoryUnlock_M01Freeform
f=open(src,'rb'); f.seek(HL*SEC); hsh=f.read(HS); assert hsh.startswith(b'_ps2\\modules\\SIO2MAN.IRX 0 6641 144')
idx={}
for l in hsh.decode('latin1').split('\r\n'):
    p=l.split()
    if len(p)==4: idx[p[0].lower()]=(int(p[1]),int(p[2]),int(p[3]))
def rd(n): k,s,o=idx[n]; f.seek((B1 if k else B0)+o); return f.read(s)
tx={os.path.basename(p)[:-4]:open(p,'rb').read() for p in glob.glob(os.path.join(tex,'*.st2'))}
# ---- menu
SH='engine\\pak\\res_m_rhapsody_shell.pak'; b=rd(SH); c=chain(b); assert len(c)==1214 and c[-1][1]+c[-1][2]==len(b)
I=b'\x10\0\0\0FreeformGraffiti'
def rec(n,w,h): e=n.lower().encode(); return I+struct.pack('<I',len(e))+e+struct.pack('<HHI',w,h,UNLOCK)+bytes(22)
def addpage(d,items,cnt):
    i=d.find(I); assert struct.unpack_from('<I',d,i-4)[0]==cnt; o=i
    for _ in range(cnt): assert d[o:o+20]==I; o+=24+struct.unpack_from('<I',d,o+20)[0]+30
    assert d[o:o+20]!=I; x=b''.join(rec(n,w,h) for n,w,h,_,_ in items)
    d=bytearray(d[:i-4]+struct.pack('<I',cnt+len(items))+d[i:o]+x+d[o:]); t,z=struct.unpack_from('<2I',d,8); struct.pack_into('<2I',d,8,t+len(x),z+len(x)); return bytes(d)
H=c[0][1]; r0=parse(b,H); assert build(r0)==b[:H]
MP=b'\x0c\0\0\0MissionPiece'
def addpieces(d):
    i=d.find(MP); assert struct.unpack_from('<I',d,i-4)[0]==100; o=i; g=[[] for _ in range(5)]; base=0
    while d[o:o+16]==MP:
        n=struct.unpack_from('<I',d,o+16)[0]; e=o+20+n+24; g[struct.unpack_from('<I',d,e-8)[0]].append(d[o:e]); base+=d[o+20:o+20+n].endswith(b'_f'); o=e
    assert base==100 and [len(x) for x in g]==[33,50,81,20,39] and d[i:o]==b''.join(x for k in g for x in k)
    for n in sorted(PC): e=n.lower().encode()+b'_f'; t=TIPO[n[:2].lower()]; g[t].append(MP+struct.pack('<I',len(e))+e+struct.pack('<HH4I',256,128,2,0,0,t)+bytes(4))
    assert all(len(x)==20+struct.unpack_from('<I',x,16)[0]+24 for k in g for x in k); m=b''.join(x for k in g for x in k); k=len(m)-(o-i)
    d=bytearray(d[:i-4]+struct.pack('<I',100+len(PC))+m+d[o:]); t,z=struct.unpack_from('<2I',d,8); struct.pack_into('<2I',d,8,t+k,z+k); return bytes(d)
def addhdr(r,names,anc):
    """slot = ordem de carga; registros ordenados por nome (busca binaria); pares agrupados por pasta e ordenados"""
    N,k=r['n1'],len(names); assert r['n2']==N and len(r['arr'])==3*N
    t=[t for t in r['types'] if t['ext']==b'st2'][0]; nm=lambda o:r['blob'][o:].split(b'\0')[0].decode('latin1').lower()
    A=r['arr'][:N]; pairs=[['o',q] for q in r['arr'][N::2]]; assert r['arr'][N::2]==r['arr'][N+1::2]
    recs=[(q,x) for q in r['types'] for x in q['recs']]; link={id(x):pairs[(x[1]-N)//2] for _,x in recs}
    key=[nm(A[x[0]]) for x in t['recs']]; assert key==sorted(key)
    S=1+next(x[0] for x in t['recs'] if nm(A[x[0]])==anc)
    for q,x in recs:
        if (x[0]&0xffff)>=S: x[0]+=k
    A[S:S]=[None]*k
    for j,n in enumerate(names):
        off=len(r['blob']); r['blob']+=n.encode()+b'\0'; A[S+j]=off; p=['n',off]
        at=0
        while at<len(t['recs']) and nm(A[t['recs'][at][0]])<n: at+=1
        prev=t['recs'][at-1]; assert nm(A[prev[0]])[:3]==n[:3]
        pairs.insert([id(q) for q in pairs].index(id(link[id(prev)]))+1,p)
        x=[S+j,0,[(prev[2][0][0],0,len(tx[n]))]]; t['recs'].insert(at,x); link[id(x)]=p; recs.append((t,x))
    M=N+k; pos={id(q):i for i,q in enumerate(pairs)}
    for _,x in recs: q=M+2*pos[id(link[id(x)])]; assert len(x[2])==1; x[1]=q; x[2]=[(x[2][0][0],q+1,x[2][0][2])]
    r['arr']=A+[q[1] for q in pairs for _ in(0,1)]; r['n1']=r['n2']=M; t['c1']+=k; t['c2']+=k
    key=[nm(A[x[0]]) for x in t['recs']]; assert key==sorted(key) and len(r['arr'])==3*M
    assert all(nm(A[x[0]&0xffff])==nm(r['arr'][x[1]]) for _,x in recs)
    return build(r)
hd=None; PN=[n.lower()+'_f' for n in sorted(PC)]
# as miniaturas precisam seguir a ordem em que as paginas as citam: cada grupo entra logo apos o ultimo do seu tipo
def itens(d): return [d[m.end()+4:m.end()+4+struct.unpack_from('<I',d,m.end())[0]].decode().lower() for m in re.finditer(rb'\x0c\0\0\0MissionPiece|\x10\0\0\0FreeformGraffiti',d)]
def ultimo(pg): return next(itens(b[r[1]:r[1]+r[2]])[-1] for r in c if r[6].endswith('\\blackbook_'+pg+'.xbl_xml'))
GR={'am_traneb05_01_f':'am','ru_tranem11_14_f3':'ru','at_traneb07_01_f':'at','wp_traneb07_01_f':'wp','aw_tranem08_17_f3':'aw'}
GR={k:[n for n in PN if n[:2]==v] for k,v in GR.items()}; GR[ultimo('aerosol')]=[n.lower() for n,*_ in AER]; GR[ultimo('posters')]=[n.lower() for n,*_ in POS]
for k,v in GR.items(): hd=addhdr(r0,v,k) if v else hd
q=parse(hd,len(hd)); assert build(q)==hd
parts=[]
tpl=next(b[r[1]:r[1]+r[2]-r[3]] for r in c if r[6].endswith('ff_aerosolm01_01.st2')); novos={}
for n in PN+[n.lower() for n,*_ in AER+POS]:
    s=tx[n]; path=f'interfc\\front_end\\tag_art\\{n}.st2'.encode()
    nl=struct.unpack_from('<I',tpl,20)[0]; novos[n]=(struct.pack('<6I',1,0,24+len(path)+len(tpl)-24-nl+len(s),len(s),0,len(path))+path+tpl[24+nl:]+s)
for r in c:
    d=b[r[1]:r[1]+r[2]]
    if r[6].endswith('\\blackbook_aerosol.xbl_xml'): d=addpage(d,AER,65)
    if r[6].endswith('\\blackbook_pieces.xbl_xml'): d=addpieces(d)
    if r[6].endswith('\\blackbook_posters.xbl_xml'): d=addpage(d,POS,77)
    parts.append(d)
    if 'tag_art' in r[6]: parts+=[novos[n] for n in GR.get(r[6].split('\\')[-1][:-4],[])]
out=[hd]; pos=len(hd)
for d in parts:
    d=bytearray(d); struct.pack_into('<I',d,4,pos); assert struct.unpack_from('<I',d,8)[0]==len(d); out.append(bytes(d)); pos+=len(d)
shell=b''.join(out)
k=chain(shell); assert [r[6].split('\\')[-1][:-4] for r in k if 'tag_art' in r[6]]==[n for r in k if '\\blackbook_' in r[6] for n in itens(shell[r[1]:r[1]+r[2]])],'ordem das miniaturas'
assert len(chain(shell))==1214+12+len(PC)
# ---- copia e grava
shutil.copyfile(src,dst); g=open(dst,'r+b'); size=os.path.getsize(dst)
def ff(n,w,h,t): return f'<Freeform Name="{n}" TextureFile="{n}" Width="{w}" Height="{h}">\r\n<FreeformType>{t}</FreeformType>\r\n'+('<Color red="255" green="255" blue="255"/>\r\n' if t=='Aerosol' else '')+'</Freeform>\r\n'
new=''.join(ff(n,w,h,'Aerosol') for n,_,_,w,h in AER)+''.join(ff(n,w,h,'Poster') for n,_,_,w,h in POS)
cor=lambda c:'<Color red="%d" green="%d" blue="%d"/>\n'%tuple(c)
def ta(n):
    w,h,x=DIM[n[:2]]; c=PC[n]; t={'RU':'Roller','WP':'WheatPaste'}.get(n[:2],'Aerosol')
    return f'<TagArea Name="{n}" Width="{w}" Height="{h}" Complex="{x}">\n<TagType>{t}</TagType>\n<Texture File="{n}"/>\n'+('' if n[:2]=='RU' else cor(c[0]))+'<DripPalette>\n'+''.join(map(cor,c))+'</DripPalette>\n</TagArea>\n'
new=(new+''.join(ta(n) for n in sorted(PC))).replace('\r','')
lv=0
for n,(k,s,o) in idx.items():
    if not n.endswith('.pak') or n==SH: continue
    d=rd(n); i=d.find(b'gameinfo\\tagareas.xml\0')
    if i<0: continue
    a=d.find(b'<?xml',i); e=d.find(b'</tagareas>',a); assert 0<a-i<64 and e>0 and d.find(b'<?xml',a+5)>e or d.find(b'<?xml',a+5)<0
    x=re.sub(r'(?m)^[\t ]+','',d[a:e].decode('latin1').replace('\r\n','\n')); y=(x+new).encode('latin1'); assert len(y)<=e-a
    g.seek((B1 if k else B0)+o+a); g.write(y+b' '*(e-a-len(y))); lv+=1
print('fases atualizadas',lv,'folga xml',e-a-len(y))
cur=L1; lines=[]
def put(d):
    global cur
    o=cur; g.seek(B1+o); g.write(d+bytes(-len(d)%SEC)); cur+=(len(d)+SEC-1)//SEC*SEC; return o
o=put(shell); h=hsh.decode('latin1'); old=[l for l in h.split('\r\n') if l.lower().startswith(SH+' ')]; assert len(old)==1
h=h.replace(old[0],f'{old[0].split()[0]} 1 {len(shell)} {o}')
if not h.endswith('\r\n'): h+='\r\n'
for n in sorted(tx):
    o=put(tx[n]); h+=f'engine\\textures\\tag_art\\{n}.st2 1 {len(tx[n])} {o}\r\n'
newL1=cur; hb=h.encode('latin1'); hl=(B1+cur)//SEC; put(hb); assert B1+cur<=size
# ---- diretorio da ISO
def patchrec(name,lba,sz):
    g.seek(0); d=g.read(289*SEC); hits=[m.start() for m in re.finditer(re.escape(name),d)]; n=0
    for q in hits:
        r=q-33
        if d[q-1]==len(name) and struct.unpack_from('<I',d,r+2)[0]==struct.unpack_from('>I',d,r+6)[0]:
            g.seek(r+2); g.write(struct.pack('<I',lba)+struct.pack('>I',lba)+struct.pack('<I',sz)+struct.pack('>I',sz)); n+=1
    assert n==1,(name,n)
patchrec(b'PS2PAK.HSH;1',hl,len(hb)); patchrec(b'PS2PAK_1.PK2;1',949774,newL1); g.close()
print('ok shell',len(shell),'hsh',len(hb),'lba',hl,'livre',size-B1-cur)
