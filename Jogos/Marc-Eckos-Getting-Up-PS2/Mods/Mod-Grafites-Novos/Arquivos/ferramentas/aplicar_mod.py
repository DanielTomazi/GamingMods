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
PC=json.load(open(os.path.join(tex,'..','pieces.json'))) # nome -> 4 cores de escorrido
DIM={'AT':(4,2,'false'),'AW':(4,2,'true'),'AM':(4,2,'true'),'RU':(6,3,'false'),'WP':(4,2,'false')}
TIPO={'am':0,'ru':1,'at':2,'wp':3,'aw':4}
f=open(src,'rb'); f.seek(HL*SEC); hsh=f.read(HS); assert hsh.startswith(b'_ps2\\modules\\SIO2MAN.IRX 0 6641 144')
idx={}
for l in hsh.decode('latin1').split('\r\n'):
    p=l.split()
    if len(p)==4: idx[p[0].lower()]=(int(p[1]),int(p[2]),int(p[3]))
def rd(n): k,s,o=idx[n]; f.seek((B1 if k else B0)+o); return f.read(s)
tx={os.path.basename(p)[:-4]:open(p,'rb').read() for p in glob.glob(os.path.join(tex,'*.st2'))}
# ---- menu
SH='engine\\pak\\res_m_rhapsody_shell.pak'; b=rd(SH); c=chain(b); assert len(c)==1214 and c[-1][1]+c[-1][2]==len(b)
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
GR={'am_traneb05_01_f':'am','ru_tranem11_14_f3':'ru','at_traneb07_01_f':'at','wp_traneb07_01_f':'wp','aw_tranem08_17_f3':'aw'}
GR={k:[n for n in PN if n[:2]==v] for k,v in GR.items()}
for k,v in GR.items(): hd=addhdr(r0,v,k) if v else hd
q=parse(hd,len(hd)); assert build(q)==hd
parts=[]
tpl=next(b[r[1]:r[1]+r[2]-r[3]] for r in c if r[6].endswith('ff_aerosolm01_01.st2')); novos={}
for n in PN:
    s=tx[n]; path=f'interfc\\front_end\\tag_art\\{n}.st2'.encode()
    nl=struct.unpack_from('<I',tpl,20)[0]; novos[n]=(struct.pack('<6I',1,0,24+len(path)+len(tpl)-24-nl+len(s),len(s),0,len(path))+path+tpl[24+nl:]+s)
for r in c:
    d=b[r[1]:r[1]+r[2]]
    if r[6].endswith('\\blackbook_pieces.xbl_xml'): d=addpieces(d)
    parts.append(d)
    if 'tag_art' in r[6]: parts+=[novos[n] for n in GR.get(r[6].split('\\')[-1][:-4],[])]
out=[hd]; pos=len(hd)
for d in parts:
    d=bytearray(d); struct.pack_into('<I',d,4,pos); assert struct.unpack_from('<I',d,8)[0]==len(d); out.append(bytes(d)); pos+=len(d)
shell=b''.join(out)
k=chain(shell); assert [r[6].split('\\')[-1][:-4] for r in k if 'tag_art' in r[6]]==[n for r in k if '\\blackbook_' in r[6] for n in itens(shell[r[1]:r[1]+r[2]])],'ordem das miniaturas'
assert len(chain(shell))==1214+len(PC)
# ---- copia e grava
shutil.copyfile(src,dst); g=open(dst,'r+b'); size=os.path.getsize(dst)
cor=lambda c:'<Color red="%d" green="%d" blue="%d"/>\n'%tuple(c)
def ta(n):
    w,h,x=DIM[n[:2]]; c=PC[n]; t={'RU':'Roller','WP':'WheatPaste'}.get(n[:2],'Aerosol')
    return f'<TagArea Name="{n}" Width="{w}" Height="{h}" Complex="{x}">\n<TagType>{t}</TagType>\n<Texture File="{n}"/>\n'+('' if n[:2]=='RU' else cor(c[0]))+'<DripPalette>\n'+''.join(map(cor,c))+'</DripPalette>\n</TagArea>\n'
new=''.join(ta(n) for n in sorted(PC)).replace('\r','').replace('\n','')
# A lista de cada fase tem tamanho fixo. O espaco extra vem de compactar, sem mudar o conteudo, a propria lista e tres
# arquivos de texto que ficam logo antes dela no pacote; tudo que vem depois continua na mesma posicao.
def semespaco(t): return re.sub(rb'>\s+<',b'><',re.sub(rb'<!--.*?-->',b'',t,flags=re.S))
def semcoment(t): return re.sub(rb'(?m)^[ \t]*(#[^\n]*)?\r?\n',b'',t)
CP={'gameinfo\\aiclass.xml':semespaco,'gameinfo\\weaponproperties.pin':semcoment,'gameinfo\\screenelement.txt':semcoment}
lv=0; folga=10**9
for n,(k,s,o) in idx.items():
    if not n.endswith('.pak') or n==SH: continue
    d=rd(n)
    if d.find(b'gameinfo\\tagareas.xml\0')<0: continue
    c=chain(d); z=next(i for i,r in enumerate(c) if r[6].lower()=='gameinfo\\tagareas.xml'); p=next(i for i in range(z) if c[i][6].lower()=='gameinfo\\aiclass.xml')
    assert z-p==6; ini,fim=c[p][1],c[z][1]+c[z][2]; out=[]; tam={}; pos=ini
    def poe(r,corpo):
        global pos
        x=bytearray(d[r[1]:r[1]+r[2]-r[3]]); struct.pack_into('<3I',x,4,pos,len(x)+len(corpo),len(corpo)); out.append(bytes(x)+corpo); pos+=len(out[-1]); tam[r[6].lower()]=len(corpo)
    for r in c[p:z]: t=d[r[1]+r[2]-r[3]:r[1]+r[2]]; poe(r,CP.get(r[6].lower(),bytes)(t))
    r=c[z]; t=semespaco(d[r[1]+r[2]-r[3]:r[1]+r[2]]).rstrip(); assert t.endswith(b'</tagareas>')
    t=t[:-11]+new.encode('latin1'); livre=fim-pos-(r[2]-r[3])-len(t)-13; assert livre>=0,('nao cabe na fase',n,livre); folga=min(folga,livre)
    poe(r,t+b' '*livre+b'</tagareas>\r\n'); assert pos==fim
    # o cabecalho do pacote tambem guarda o tamanho de cada arquivo
    H=c[0][1]; h=parse(d,H); assert build(h)==d[:H]; nm=lambda q:h['blob'][q:].split(b'\0')[0].decode('latin1').lower(); m=0
    for ty in h['types']:
        for x in ty['recs']:
            q='gameinfo\\'+nm(h['arr'][x[0]&0xffff])+'.'+ty['ext'].decode().lower()
            if q in tam and q in list(CP)+['gameinfo\\tagareas.xml']: v=x[2][0]; assert len(x[2])==1 and v[2]==next(r[3] for r in c[p:z+1] if r[6].lower()==q); x[2]=[(v[0],v[1],tam[q])]; m+=1
    assert m==4; hb=build(h); assert len(hb)==H
    e=hb+d[H:ini]+b''.join(out)+d[fim:]; assert len(e)==len(d) and [(r[1],r[6]) for r in chain(e)][z+1:]==[(r[1],r[6]) for r in c][z+1:]
    g.seek((B1 if k else B0)+o); g.write(e[:fim]); lv+=1
print('fases atualizadas',lv,'folga na lista',folga)
cur=L1; lines=[]
def put(d):
    global cur
    o=cur; g.seek(B1+o); g.write(d+bytes(-len(d)%SEC)); cur+=(len(d)+SEC-1)//SEC*SEC; return o
o=put(shell); h=hsh.decode('latin1'); old=[l for l in h.split('\r\n') if l.lower().startswith(SH+' ')]; assert len(old)==1
h=h.replace(old[0],f'{old[0].split()[0]} 1 {len(shell)} {o}')
if not h.endswith('\r\n'): h+='\r\n'
# as texturas ocupam o lugar do menu original, que deixou de ser usado
k0,s0,o0=idx[SH]; assert k0==0 and o0%SEC==0 and not any(k==0 and n!=SH and o<o0+s0 and o+z>o0 for n,(k,z,o) in idx.items()); t0=o0
for n in sorted(tx):
    z=len(tx[n]); assert t0+z<=o0+s0; g.seek(B0+t0); g.write(tx[n]); h+=f'engine\\textures\\tag_art\\{n}.st2 0 {z} {t0}\r\n'; t0+=(z+SEC-1)//SEC*SEC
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
