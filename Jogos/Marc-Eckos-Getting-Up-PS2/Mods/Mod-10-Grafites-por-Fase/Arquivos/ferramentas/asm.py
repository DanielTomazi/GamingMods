"""Montador MIPS minimo (so o que o mod usa)."""
import re
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
I={'addiu':9,'slti':10,'sltiu':11,'andi':12,'ori':13,'xori':14}
M={'lw':35,'sw':43,'lbu':36,'sb':40,'ld':55,'sd':63,'lhu':37}
F={'addu':33,'subu':35,'or':37,'xor':38}
def asm(txt,org,sym):
    """retorna {endereco: palavra}, simbolos. '.org X' muda de lugar"""
    sym=dict(sym)
    def num(s):
        s=s.strip()
        if s in sym: return sym[s]
        return int(s,0)
    for ps in(0,1):
        pc=org; out={}
        for l in txt.splitlines():
            l=l.split('#')[0].strip()
            if not l: continue
            if l.endswith(':'): 
                if ps==0: assert l[:-1] not in sym,l
                sym[l[:-1]]=pc; continue
            op,_,a=l.partition(' '); a=[x.strip() for x in a.split(',')] if a.strip() else []
            if op=='.org': pc=num(a[0]); continue
            def tgt(s): return pc if ps==0 and s not in sym and not re.match(r'^(0x)?[0-9a-f]+$',s) else num(s)
            def imm(s): 
                v=num(s); return v&0xffff
            if op=='nop': w=0
            elif op=='move': w=R[a[1]]<<21|R[a[0]]<<11|33
            elif op=='li': v=num(a[1]); assert -32768<=v<32768; w=9<<26|R[a[0]]<<16|v&0xffff
            elif op=='lui': w=15<<26|R[a[0]]<<16|imm(a[1])
            elif op in I: v=num(a[2]); assert -32768<=v<65536; w=I[op]<<26|R[a[1]]<<21|R[a[0]]<<16|v&0xffff
            elif op in M: o,b=re.match(r'(.*)\((\w+)\)',a[1]).groups(); v=num(o or '0'); assert -32768<=v<32768; w=M[op]<<26|R[b]<<21|R[a[0]]<<16|v&0xffff
            elif op in F: w=R[a[1]]<<21|R[a[2]]<<16|R[a[0]]<<11|F[op]
            elif op in('sll','srl'): w=R[a[1]]<<16|R[a[0]]<<11|num(a[2])<<6|(0 if op=='sll' else 2)
            elif op=='multu': w=R[a[0]]<<21|R[a[1]]<<16|25
            elif op=='mflo': w=R[a[0]]<<11|18
            elif op=='jr': w=R[a[0]]<<21|8
            elif op in('j','jal'): w=(2 if op=='j' else 3)<<26|tgt(a[0])>>2
            elif op in('b','beq','bne','beqz','bnez','bgez'):
                t=tgt(a[-1]); d=(t-pc-4)>>2; assert -32768<=d<32768; d&=0xffff
                w={'b':lambda:4<<26,'beq':lambda:4<<26|R[a[0]]<<21|R[a[1]]<<16,'bne':lambda:5<<26|R[a[0]]<<21|R[a[1]]<<16,'beqz':lambda:4<<26|R[a[0]]<<21,'bnez':lambda:5<<26|R[a[0]]<<21,'bgez':lambda:1<<26|R[a[0]]<<21|1<<16}[op]()|d
            else: raise ValueError(l)
            assert pc not in out,('sobreposto',hex(pc)); out[pc]=w; pc+=4
    return out,sym
