import struct
def parse(b,H):
    """cabecalho do pak -> dict (sem perdas)"""
    U=lambda o:struct.unpack_from('<I',b,o)[0]
    sz,total=U(0x24),U(0x2c); r={'pre':b[:0x30],'arr':list(struct.unpack_from(f'<{total}I',b,0x30))}
    o=0x30+4*total; r['blob']=b[o:o+sz]; o+=sz
    r['n1'],r['n2'],nf=struct.unpack_from('<3I',b,o); o+=12; r['folders']=b[o-4+4:o+38*nf-0]; r['nf']=nf; o+=38*nf
    # tipos
    r['types']=[]; 
    while True:
        i=U(o); 
        if i==0xffffffff: r['tail']=b[o:H]; break
        t={'id':i}; o+=4; n=U(o); t['ext']=b[o+4:o+4+n]; o+=4+n; t['k']=U(o); nn=U(o+4); o+=8; t['dirs']=[]
        for _ in range(nn): n=U(o); t['dirs'].append(b[o+4:o+4+n]); o+=4+n
        t['c1'],t['c2']=U(o),U(o+4); o+=8; t['recs']=[]
        yield_n=t['c2']
        for _ in range(yield_n):
            a,idx,cnt=struct.unpack_from('<IHI',b,o); o+=10; assert 0<cnt<50,(hex(o),i,t['ext'],len(t['recs']),a,idx,cnt)
            v=[]
            for _ in range(cnt): v.append(struct.unpack_from('<HHI',b,o)); o+=8
            t['recs'].append([a,idx,v])
        r['types'].append(t)
    return r
def build(r):
    S=lambda x:struct.pack('<I',len(x))+x
    pre=bytearray(r['pre']); struct.pack_into('<I',pre,0x1c,len(r['blob'])); struct.pack_into('<I',pre,0x24,len(r['blob'])); struct.pack_into('<I',pre,0x2c,len(r['arr']))
    o=bytes(pre)+struct.pack(f"<{len(r['arr'])}I",*r['arr'])+r['blob']+struct.pack('<3I',r['n1'],r['n2'],r['nf'])+r['folders']
    for t in r['types']:
        o+=struct.pack('<I',t['id'])+S(t['ext'])+struct.pack('<2I',t['k'],len(t['dirs']))+b''.join(map(S,t['dirs']))+struct.pack('<2I',t['c1'],t['c2'])
        for a,i,v in t['recs']: o+=struct.pack('<IHI',a,i,len(v))+b''.join(struct.pack('<HHI',*x) for x in v)
    return o+r['tail']
