from fab import *
D = lambda ck, d, clr, pr, q, nq: dict(ck=ck, d=d, clr=clr, pr=pr, q=q, nq=nq)
JK = lambda ck, j, k, q, nq, clr=None, pr=None: {x: y for x, y in dict(ck=ck, j=j, k=k, clr=clr, pr=pr, q=q, nq=nq).items() if y}
def ff(nome, n, canais, t, pol='C', g=None, v=None, **k):
    X = FF(canais, **k); Chip(nome, n, X, g, v, t, clk={i: pol for i in {c['ck'] for c in canais}}, rnd=12)
ff('7474', 14, [D(3,2,1,4,5,6), D(11,12,13,10,9,8)], '2 flip-flops D')
ff('7470', 14, [dict(ck=12, j=(3,4), k=(10,11), clr=2, pr=13, q=8, nq=6)], 'flip-flop JK com portas, borda de subida', jf=(lambda p: p[3] and p[4] and not p[5], lambda p: p[10] and p[11] and not p[9]))
CIS['7470'].mod.ent = CIS['7470'].mod.ent + (5, 9)
ff('7472', 14, [dict(ck=12, j=(3,4,5), k=(9,10,11), clr=2, pr=13, q=8, nq=6)], 'flip-flop JK mestre-escravo com portas', sobe=False)
ff('7473', 14, [JK(1,14,3,12,13,2), JK(5,7,10,9,8,6)], '2 flip-flops JK com clear', sobe=False, g=11, v=4)
ff('74107', 14, [JK(12,1,4,3,2,13), JK(9,8,11,5,6,10)], '2 flip-flops JK com clear', sobe=False)
ff('7476', 16, [JK(1,4,16,15,14,3,2), JK(6,9,12,11,10,8,7)], '2 flip-flops JK com preset e clear', sobe=False, g=13, v=5)
ff('74109', 16, [JK(4,2,3,6,7,1,5), JK(12,14,13,10,9,15,11)], '2 flip-flops J-/K, borda de subida', nk=True)
ff('74112', 16, [JK(1,3,2,5,6,15,4), JK(13,11,12,9,7,14,10)], '2 flip-flops JK, borda de descida', sobe=False)
ff('74113', 14, [JK(1,3,2,5,6,None,4), JK(13,11,12,9,8,None,10)], '2 flip-flops JK com preset', sobe=False)
ff('74114', 14, [JK(13,3,2,5,6,1,4), JK(13,11,12,9,8,1,10)], '2 flip-flops JK, clock e clear comuns', sobe=False)
ff('7478_LS', 14, [JK(1,3,14,13,12,5,2), JK(1,10,7,8,9,5,6)], '2 flip-flops JK, clock e clear comuns (pinagem LS)', sobe=False, g=11, v=4)
def reg(nome, n, pares, ck, t, pol='C', g=None, v=None, **k): Chip(nome, n, REG(pares, ck, **k), g, v, t, clk={ck: pol}, rnd=8)
Q8 = ((3,2),(4,5),(7,6),(8,9),(13,12),(14,15),(17,16),(18,19)); L8 = tuple((i, 21-i) for i in range(2, 10)); OE1 = ((1,0),)
reg('74273', 20, Q8, 11, '8 flip-flops D com clear', clr=1); reg('74377', 20, Q8, 11, '8 flip-flops D com enable', en=1)
reg('74374', 20, Q8, 11, '8 flip-flops D, 3-state', oe=OE1); reg('74534', 20, Q8, 11, '8 flip-flops D, 3-state, saida invertida', oe=OE1, inv=True)
reg('74373', 20, Q8, 11, '8 latches, 3-state', oe=OE1, latch=1); reg('74533', 20, Q8, 11, '8 latches, 3-state, saida invertida', oe=OE1, latch=1, inv=True)
reg('74574', 20, L8, 11, '8 flip-flops D, 3-state', oe=OE1); reg('74564', 20, L8, 11, '8 flip-flops D, 3-state, saida invertida', oe=OE1, inv=True); reg('74576', 20, L8, 11, '8 flip-flops D, 3-state, saida invertida', oe=OE1, inv=True)
reg('74573', 20, L8, 11, '8 latches, 3-state', oe=OE1, latch=1); reg('74563', 20, L8, 11, '8 latches, 3-state, saida invertida', oe=OE1, latch=1, inv=True); reg('74580', 20, L8, 11, '8 latches, 3-state, saida invertida', oe=OE1, latch=1, inv=True)
H6 = ((3,2),(4,5),(6,7),(11,10),(13,12),(14,15)); F4 = ((4,2,3),(5,7,6),(12,10,11),(13,15,14))
reg('74174', 16, H6, 9, '6 flip-flops D com clear', clr=1); reg('74378', 16, H6, 9, '6 flip-flops D com enable', en=1)
reg('74175', 16, F4, 9, '4 flip-flops D com clear, saidas complementares', clr=1); reg('74379', 16, F4, 9, '4 flip-flops D com enable, saidas complementares', en=1)
reg('74173', 16, ((14,3),(13,4),(12,5),(11,6)), 7, '4 flip-flops D, 3-state, 2 enables', clr=15, cla=1, en=(9,10), oe=((1,0),(2,0)))
def LAT(grupos):                                     # latches com enables separados: [(en, [(d,q,nq)])]
    fl = [(e, x) for e, l in grupos for x in l]
    return ESTADO([e for e, _ in grupos] + [x[0] for _, x in fl], [q for _, x in fl for q in x[1:] if q], len(fl),
                  lambda s, p: [p[x[0]] if p[e] else a for (e, x), a in zip(fl, s.q)],
                  lambda q, p: {o: None if a is None else b(a if k == 0 else not a) for (e, x), a in zip(fl, q) for k, o in enumerate(x[1:]) if o})
Chip('7475', 16, LAT([(13,[(2,16,1),(3,15,14)]),(4,[(6,10,11),(7,9,8)])]), 12, 5, '4 latches com saidas complementares'); Chip('7477', 14, LAT([(12,[(1,14),(2,13)]),(3,[(5,9),(6,8)])]), 11, 4, '4 latches')
Chip('74375', 16, LAT([(4,[(1,3,2),(7,5,6)]),(12,[(9,11,10),(15,13,14)])]), nota='4 latches com saidas complementares')
Chip('74100', 24, LAT([(23,[(2,5),(3,4),(22,19),(21,20)]),(12,[(11,8),(10,9),(15,18),(16,17)])]), 7, 24, '2 x 4 latches')
def f116(k0):
    pass
def L116():
    A = ((4,5),(6,7),(8,9),(10,11)); B_ = ((16,17),(18,19),(20,21),(22,23))
    def f(s, p):
        o = list(s.q)
        for base, G, clr, l in ((0,(2,3),1,A),(4,(14,15),13,B_)):
            for k, (d, _) in enumerate(l):
                if not p[clr]: o[base+k] = 0
                elif not p[G[0]] and not p[G[1]]: o[base+k] = p[d]
        return o
    return ESTADO((1,2,3,13,14,15)+tuple(d for d, _ in A+B_), tuple(q for _, q in A+B_), 8, f, lambda q, p: {o: b(x) for (_, o), x in zip(A+B_, q)})
Chip('74116', 24, L116(), nota='2 x 4 latches com clear')
def f279(s, p):
    o = list(s.q); r = []
    for k, (ss, rr) in enumerate((((2,3),1),((6,),5),((11,12),10),((15,),14))):
        st = any(not p[i] for i in ss); rs = not p[rr]
        o[k] = 1 if st else 0 if rs else o[k]
        if st and rs: s.amb = getattr(s, 'amb', 0)
    return o
class M279(M):
    """/S e /R juntos: Q=H, mas o estado depois de soltar os dois e indefinido."""
    ent = (1,2,3,5,6,10,11,12,14,15); sai = (4,7,9,13); L = ((4,(2,3),1),(7,(6,),5),(9,(11,12),10),(13,(15,),14))
    def zera(s): s.q = [None]*4
    def passo(s, p):
        r = {}
        for k, (o, ss, rr) in enumerate(s.L):
            st = any(not p[i] for i in ss); rs = not p[rr]
            if st and rs: r[o] = 'H'; s.q[k] = None; continue
            if st: s.q[k] = 1
            elif rs: s.q[k] = 0
            r[o] = b(s.q[k])
        return r
Chip('74279', 16, M279, nota='4 latches /S-/R', parado={i: 1 for i in M279.ent})
def L259(dual=False, sai=(4,5,6,7,9,10,11,12), a=(1,2,3), d=13, e=14, clr=15, ea=0, ca=0):
    def f(s, p):
        o = list(s.q); en = p[e] == ea; k = num(p, a); lim = p[clr] == ca
        if lim: o = [0]*8
        if en: o[k] = p[d]
        return o
    return ESTADO(tuple(a)+(d,e,clr), sai, 8, f, lambda q, p: {o: b(x) for o, x in zip(sai, q)})
def r259(a, d, e, clr, ea, ca):
    def r():
        o = [({**kv(a,0), d:0, e:1-ea, clr:ca},'limpa'), {clr:1-ca}]
        for pad in (0b10110100, 0b01001011):
            for k in range(8): o += [({**kv(a,k), d:pad>>k&1}, f'endereco {k}'), {e:ea}, {e:1-ea}]
        o += [{clr:ca}] + [x for k in range(8) for x in ({e:1-ea, **kv(a,k), d:1}, {e:ea})] + [{e:1-ea},{clr:1-ca}]
        return o
    return r
Chip('74259', 16, L259(), nota='latch enderecavel de 8 bits', rot=r259((1,2,3),13,14,15,0,0))
class M256(M):
    ent = (1,2,3,13,14,15); sai = (4,5,6,7,9,10,11,12)
    def zera(s): s.q = [None]*8
    def passo(s, p):
        k = num(p, (1,2))
        if not p[15]: s.q = [0]*8
        if not p[14]: s.q[k] = p[3]; s.q[4+k] = p[13]
        return {o: b(x) for o, x in zip(s.sai, s.q)}
Chip('74256', 16, M256, nota='2 latches enderecaveis de 4 bits', rot=lambda: [{15:0,14:1},{15:1}] + [y for d in (0b0110,0b1001) for k in range(4) for y in ({**kv((1,2),k),3:d>>k&1,13:1-(d>>k&1)},{14:0},{14:1})])
# memorias 4x4
for nome, z, t in (('74170',1,'memoria 4x4, coletor aberto'),('74670',0,'memoria 4x4, 3-state')):
    class X(M):
        ent = (15,1,2,3,14,13,12,5,4,11); sai = (10,9,7,6); Z = z
        def zera(s): s.q = [None]*16
        def passo(s, p):
            if not p[12]: w = num(p, (14,13)); s.q[4*w:4*w+4] = [p[i] for i in (15,1,2,3)]
            w = num(p, (5,4)); l = s.q[4*w:4*w+4]
            return {o: 'Z' if p[11] else (oc(x) if s.Z else b(x)) for o, x in zip(s.sai, l)}
    def r670():
        o = [{12:1,11:1}]
        for pad in ((1,2,4,8),(14,13,11,7),(5,10,3,12),(10,5,12,3)):
            for a in range(4): o += [({**kv((14,13),a),**kv((15,1,2,3),pad[a])}, f'grava {pad[a]:04b} na palavra {a}'), {12:0}, {12:1}]
            for a in range(4): o.append(({11:0,**kv((5,4),a)}, f'le a palavra {a}'))
        return o + [{11:1}]
    Chip(nome, 16, X, nota=t, rot=r670)
class M189(M):                                       # 16x4: /CS 2, /WE 3, A 1,15,14,13, D 4,6,10,12, /O 5,7,9,11
    ent = (1,2,3,4,6,10,12,13,14,15); sai = (5,7,9,11); s_ = staticmethod(b); wr = 'Z'
    def zera(s): s.q = [None]*64
    def passo(s, p):
        w = num(p, (1,15,14,13)); n = s.wr
        if not p[2] and not p[3]: s.q[4*w:4*w+4] = [p[i] for i in (4,6,10,12)]
        if p[2]: return dict.fromkeys(s.sai, 'Z' if p[3] or n else None)
        if not p[3]: return dict.fromkeys(s.sai, 'Z' if n else None)
        return {o: None if x is None else s.s_(not x) for o, x in zip(s.sai, s.q[4*w:4*w+4])}
def r189():
    o = [{2:1,3:1}]
    for pad in (lambda a: a, lambda a: 15-a, lambda a: 5 if (a ^ a>>1 ^ a>>2 ^ a>>3) & 1 else 10):
        for a in range(16): o += [{3:1,2:0,**kv((1,15,14,13),a),**kv((4,6,10,12),pad(a))},{3:0},{3:1}]
        for a in range(16): o.append({**kv((1,15,14,13),a)})
    return o + [{2:1}]
Chip('74189', 16, M189, nota='RAM 16x4, 3-state, saida invertida', rot=r189, vmax=300)
Chip('74289', 16, type('M289', (M189,), dict(s_=staticmethod(oc), wr=None)), nota='RAM 16x4, coletor aberto, saida invertida', rot=r189, vmax=300)
Chip('7489', 16, type('M7489', (M189,), dict(s_=staticmethod(oc), wr=None)), nota='RAM 16x4, coletor aberto, saida invertida', rot=r189, vmax=300)
Chip('74219', 16, type('M219', (M189,), dict(s_=staticmethod(lambda x: b(not x)), wr='Z')), nota='RAM 16x4, 3-state, saida direta', rot=r189, vmax=300)
Chip('74319', 16, type('M319', (M189,), dict(s_=staticmethod(lambda x: oc(not x)), wr=None)), nota='RAM 16x4, coletor aberto, saida direta', rot=r189, vmax=300)
# ---------------------------------------------------------------- contadores
def c16(mod, sincl):                                   # 160..163
    def f(s, p, n):
        if s.sobe(p, 2):
            if sincl and not p[1]: n = 0
            elif p[1] or sincl:
                if not p[9]: n = num(p, (3,4,5,6))
                elif p[7] and p[10]: n = mais(n, mod)
        if not sincl and not p[1]: n = 0
        return n
    return CNT((1,2,3,4,5,6,7,9,10), (11,12,13,14,15), f, lambda n, p: {**bits(n, (14,13,12,11)), 15: 'L' if not p[10] else None if n is None else b(n == mod-1)})
def r16(mod): return lambda: [({1:0,9:1,7:0,10:0,2:1},''),{2:'K'},({1:1},'')] + [({7:1,10:1},'')] + [({2:'K'},f'conta {k%mod}') for k in range(1,mod+3)] + [({7:0},''),{2:'K'},{7:1,10:0},{2:'K'},{10:1},({9:0,**kv((3,4,5,6),mod-1)},'carrega'),{2:'K'},{10:0},{10:1,9:1},{2:'K'}]
for nome, mod, sc, t in (('74160',10,0,'contador decada, clear assincrono'),('74161',16,0,'contador de 4 bits, clear assincrono'),('74162',10,1,'contador decada, clear sincrono'),('74163',16,1,'contador de 4 bits, clear sincrono')):
    Chip(nome, 16, c16(mod, sc), nota=t, clk={2:'K'}, rot=r16(mod))
def c168(mod):
    def f(s, p, n):
        if s.sobe(p, 2):
            if not p[9]: n = num(p, (3,4,5,6))
            elif not p[7] and not p[10]: n = mais(n, mod, 1 if p[1] else -1)
        return n
    return CNT((1,2,3,4,5,6,7,9,10), (11,12,13,14,15), f, lambda n, p: {**bits(n, (14,13,12,11)), 15: 'H' if p[10] else None if n is None or n >= mod else b(not (n == (mod-1 if p[1] else 0)))})
def r168(mod): return lambda: [({1:1,9:0,7:1,10:1,2:1,3:0,4:0,5:0,6:0},'carrega 0'),{2:'K'},{9:1,7:0,10:0}] + [({2:'K'},f'sobe {k%mod}') for k in range(1,mod+3)] + [({1:0},'desce')] + [{2:'K'} for k in range(mod+2)]
for nome, mod, t in (('74168',10,'contador decada sobe/desce sincrono'),('74169',16,'contador de 4 bits sobe/desce sincrono'),('74668',10,'contador decada sobe/desce sincrono'),('74669',16,'contador de 4 bits sobe/desce sincrono')): Chip(nome, 16, c168(mod), nota=t, clk={2:'K'}, rot=r168(mod))
def c190(mod):
    def f(s, p, n):
        if not p[11]: return num(p, (15,1,10,9))
        if s.sobe(p, 14) and not p[4]: n = mais(n, mod, -1 if p[5] else 1)
        return n
    def out(n, p):
        t = None if n is None or n >= mod else n == (0 if p[5] else mod-1)
        return {**bits(n, (3,2,6,7)), 12: b(t), 13: None if t is None else b(not (t and not p[4] and not p[14]))}
    return CNT((15,1,10,9,11,4,5,14), (3,2,6,7,12,13), f, out)
def r190(mod): return lambda: [({14:1,4:1,5:0,11:0},'carrega 0'),{11:1},{4:0}] + [({14:'K'},f'sobe {k%mod}') for k in range(1,mod)] + [({14:0},'clock baixo: /RCO'),({14:1},''),{14:'K'},{14:'K'},({5:1},'desce')] + [{14:'K'} for _ in range(2)] + [({14:0},''),{14:1}] + [{14:'K'} for k in range(mod)]
for nome, mod, t in (('74190',10,'contador decada sobe/desce'),('74191',16,'contador de 4 bits sobe/desce')): Chip(nome, 16, c190(mod), nota=t, clk={14:'K'}, rot=r190(mod))
def c192(mod):
    def f(s, p, n):
        if p[14]: return 0
        if not p[11]: return num(p, (15,1,10,9))
        if s.sobe(p, 5) and p[4]: n = mais(n, mod)
        elif s.sobe(p, 4) and p[5]: n = mais(n, mod, -1)
        elif (s.sobe(p, 5) and not p[4]) or (s.sobe(p, 4) and not p[5]): n = None
        return n
    return CNT((15,1,10,9,11,14,4,5), (3,2,6,7,12,13), f, lambda n, p: {**bits(n, (3,2,6,7)), 12: 'H' if p[5] else None if n is None or n >= mod else b(not n == mod-1), 13: 'H' if p[4] else None if n is None else b(not n == 0)})
def r192(mod): return lambda: [({14:1,11:1,4:1,5:1},'limpa'),{14:0}] + [({5:'K'},f'sobe {k%mod}') for k in range(1,mod)] + [({5:0},'/CO'),{5:1},{5:'K'},{5:'K'}] + [{4:'K'} for _ in range(2)] + [({4:0},'/BO'),{4:1}] + [{4:'K'} for _ in range(mod)]
for nome, mod, t in (('74192',10,'contador decada sobe/desce, 2 clocks'),('74193',16,'contador de 4 bits sobe/desce, 2 clocks')): Chip(nome, 16, c192(mod), nota=t, clk={4:'K',5:'K'}, rot=r192(mod))
def RIP(n, ents, sais, cka, ckb, qa, qbcd, modb, zera, nove=None, seq=None):       # 90/92/93/290/293/196/197: divisor por 2 + divisor por modb
    class X(M):
        ent = tuple(ents); sai = (qa,)+tuple(qbcd)
        def zera(s): s.a = s.n = None
        def passo(s, p):
            r9 = nove and all(p[i] for i in nove); r0 = all(p[i] for i in zera)
            if s.desce(p, cka) and s.a is not None: s.a ^= 1
            if s.desce(p, ckb) and s.n is not None: s.n = (s.n + 1) % modb
            if r0: s.a = s.n = 0
            if r9: s.a, s.n = 1, 4
            c = s.n if s.n is None or seq is None else seq[s.n]
            return {qa: b(s.a), **bits(c, qbcd)}
    return X
def rrip(cka, ckb, zera, nove, modb): return lambda: ([({**{i:1 for i in nove},**{i:0 for i in zera}},'poe em 9'),({i:0 for i in nove},'')] if nove else []) + [({i:1 for i in zera},'zera'),({i:0 for i in zera},'')] + [{cka:'C'}]*3 + [{ckb:'C'}]*(modb+2)
SQ92 = [0,1,2,4,5,6]
for nome, n, cka, ckb, qa, q, mb, z, nv, sq, g, v, t in (('7490',14,14,1,12,(9,8,11),5,(2,3),(6,7),None,10,5,'contador decada 2x5'),('7492',14,14,1,12,(11,9,8),6,(6,7),None,SQ92,10,5,'contador por 12, 2x6'),('7493',14,14,1,12,(9,8,11),8,(2,3),None,None,10,5,'contador binario 2x8'),
     ('74290',14,10,11,9,(5,4,8),5,(12,13),(1,3),None,7,14,'contador decada 2x5'),('74293',14,10,11,9,(5,4,8),8,(12,13),None,None,7,14,'contador binario 2x8')):
    e = (cka, ckb)+z+(nv or ()); Chip(nome, n, RIP(n, e, None, cka, ckb, qa, q, mb, z, nv, sq), g, v, t, clk={cka:'C',ckb:'C'}, rot=rrip(cka, ckb, z, nv or (), mb))
def c196(mb):
    class X(M):
        ent = (1,3,4,6,8,10,11,13); sai = (2,5,9,12)
        def zera(s): s.a = s.n = None
        def passo(s, p):
            if s.desce(p, 8) and s.a is not None: s.a ^= 1
            if s.desce(p, 6) and s.n is not None: s.n = (s.n + 1) % mb if s.n < mb else None
            if not p[1]: s.a = p[4]; s.n = num(p, (10,3,11))
            if not p[13]: s.a = s.n = 0
            return {5: b(s.a), **bits(s.n, (9,2,12))}
    return X
for nome, mb, t in (('74196',5,'contador decada com carga'),('74197',8,'contador binario com carga'),('74176',5,'contador decada com carga'),('74177',8,'contador binario com carga')):
    Chip(nome, 14, c196(mb), nota=t, clk={8:'C',6:'C'}, rot=lambda mb=mb: [{13:0,1:1},{13:1}] + [{8:'C'}]*3 + [{6:'C'}]*(mb+2) + [({1:0,4:1,10:0,3:1,11:0},'carrega'),{4:0,10:1,3:0},{4:1,3:1},{1:1}])
class M390(M):
    ent = (1,2,4,15,14,12); sai = (3,5,6,7,13,11,10,9)
    def zera(s): s.a = [None]*2; s.n = [None]*2
    def passo(s, p):
        r = {}
        for k, (ca, cl, cb, qa, q) in enumerate(((1,2,4,3,(5,6,7)),(15,14,12,13,(11,10,9)))):
            if s.desce(p, ca) and s.a[k] is not None: s.a[k] ^= 1
            if s.desce(p, cb) and s.n[k] is not None: s.n[k] = (s.n[k]+1) % 5
            if p[cl]: s.a[k] = s.n[k] = 0
            r[qa] = b(s.a[k]); r.update(bits(s.n[k], q))
        return r
Chip('74390', 16, M390, nota='2 contadores decada 2x5', clk={1:'C',4:'C',15:'C',12:'C'}, rot=lambda: [{2:1,14:1},{2:0,14:0}] + [{1:'C'}]*3 + [{4:'C'}]*7 + [{15:'C'}] + [{12:'C'}]*8 + [{2:1},{2:0},{14:1},{14:0}])
class M393(M):
    ent = (1,2,13,12); sai = (3,4,5,6,11,10,9,8)
    def zera(s): s.n = [None]*2
    def passo(s, p):
        r = {}
        for k, (c, m, q) in enumerate(((1,2,(3,4,5,6)),(13,12,(11,10,9,8)))):
            if s.desce(p, c) and s.n[k] is not None: s.n[k] = (s.n[k]+1) % 16
            if p[m]: s.n[k] = 0
            r.update(bits(s.n[k], q))
        return r
Chip('74393', 14, M393, nota='2 contadores binarios de 4 bits', clk={1:'C',13:'C'}, rot=lambda: [{2:1,12:1},{2:0,12:0}] + [{1:'C'}]*18 + [{13:'C'}]*19 + [{2:1},{2:0},{1:'C'},{12:1},{12:0}])
class M490(M):
    ent = (1,2,4,15,14,12); sai = (3,5,6,7,13,11,10,9)
    def zera(s): s.n = [None]*2
    def passo(s, p):
        r = {}
        for k, (c, cl, s9, q) in enumerate(((1,2,4,(3,5,6,7)),(15,14,12,(13,11,10,9)))):
            if s.desce(p, c) and s.n[k] is not None: s.n[k] = (s.n[k]+1) % 10
            if p[cl] and p[s9]: s.n[k] = None
            elif p[cl]: s.n[k] = 0
            elif p[s9]: s.n[k] = 9
            r.update(bits(s.n[k], q))
        return r
Chip('74490', 16, M490, nota='2 contadores decada com clear e set-9', clk={1:'C',15:'C'}, rot=lambda: [{2:1,14:1},{2:0,14:0}] + [{1:'C'}]*12 + [{15:'C'}]*13 + [{4:1},{4:0},{1:'C'},{12:1},{12:0},{15:'C'}])
def c568(mod):
    def f(s, p, n):
        if s.sobe(p, 2):
            if not p[9]: n = 0
            elif not p[11]: n = num(p, (3,4,5,6))
            elif not p[7] and not p[12]: n = mais(n, mod, 1 if p[1] else -1)
        if not p[8]: n = 0
        return n
    def out(n, p):
        t = None if n is None or n >= mod else n == (mod-1 if p[1] else 0)
        rc = 'H' if p[12] else None if t is None else b(not t)
        cc = 'H' if p[7] or p[12] or p[2] else None if t is None else b(not t)
        return {**({o: 'Z' for o in (13,14,15,16)} if p[17] else bits(n, (16,15,14,13))), 19: rc, 18: cc}
    return CNT((1,2,3,4,5,6,7,8,9,11,12,17), (13,14,15,16,18,19), f, out)
for nome, mod, t in (('74568',10,'contador decada sobe/desce, 3-state'),('74569',16,'contador de 4 bits sobe/desce, 3-state')):
    Chip(nome, 20, c568(mod), nota=t, clk={2:'K'}, rot=lambda mod=mod: [{8:0,9:1,11:1,7:1,12:1,1:1,17:0},{8:1},{7:0,12:0}] + [{2:'K'}]*(mod-1) + [({2:0},'/CCO'),{2:1}] + [{2:'K'}]*2 + [{1:0}] + [{2:'K'}]*(mod+2) + [({17:1},'saidas em Z'),{17:0}])
# ---------------------------------------------------------------- deslocadores
Q164 = (3,4,5,6,10,11,12,13)
def f164(s, p):
    if not p[9]: return [0]*8
    if s.sobe(p, 8): return desl(s.q, p[1] and p[2])
Chip('74164', 14, ESTADO((1,2,8,9), Q164, 8, f164, lambda q, p: {o: b(x) for o, x in zip(Q164, q)}), nota='deslocador de 8 bits, saida paralela', clk={8:'C'}, rot=lambda: [{9:0,1:1,2:1},{9:1}] + [{1:x,2:1,8:'C'} for x in (1,0,0,1,1,0,1,0,1,1)] + [{1:1,2:0,8:'C'},{2:1,8:'C'}])
def f165(s, p):
    if not p[1]: return [p[i] for i in (11,12,13,14,3,4,5,6)]
    if (s.sobe(p, 2) and not p[15]) or (s.sobe(p, 15) and not p[2]): return desl(s.q, p[10])
Chip('74165', 16, ESTADO((1,2,3,4,5,6,10,11,12,13,14,15), (9,7), 8, f165, lambda q, p: {9: b(q[7]), 7: None if q[7] is None else b(not q[7])}), nota='deslocador de 8 bits, entrada paralela', clk={2:'C'},
     rot=lambda: [y for pad, x in ((0b10110010,0),(0b01001101,1)) for y in [({1:0,15:0,10:x,**kv((11,12,13,14,3,4,5,6),pad)},'carrega'),{1:1}] + [{2:'C'}]*9] + [{15:1},{2:'C'},{15:0},{10:1},{2:'C'}])
def f166(s, p):
    if not p[9]: return [0]*8
    if (s.sobe(p, 7) and not p[6]) or (s.sobe(p, 6) and not p[7]): return [p[i] for i in (2,3,4,5,10,11,12,14)] if not p[15] else desl(s.q, p[1])
Chip('74166', 16, ESTADO((1,2,3,4,5,6,7,9,10,11,12,14,15), (13,), 8, f166, lambda q, p: {13: b(q[7])}), nota='deslocador de 8 bits, carga sincrona', clk={7:'K'},
     rot=lambda: [{9:0,6:0,15:1,7:1},{9:1}] + [y for pad, x in ((0b10110010,0),(0b01001101,1)) for y in [({15:0,1:x,**kv((2,3,4,5,10,11,12,14),pad)},'carrega'),{7:'K'},{15:1}] + [{7:'K'}]*9] + [{6:1},{7:'K'},{6:0},{7:'K'}])
def f194(s, p):
    if not p[1]: return [0]*4
    if s.sobe(p, 11):
        m = p[9] + 2*p[10]
        return [s.q, [p[2]]+s.q[:3], s.q[1:]+[p[7]], [p[i] for i in (3,4,5,6)]][m]
Chip('74194', 16, ESTADO((1,2,3,4,5,6,7,9,10,11), (15,14,13,12), 4, f194, lambda q, p: {o: b(x) for o, x in zip((15,14,13,12), q)}), nota='deslocador universal de 4 bits', clk={11:'K'}, rnd=16)
def f195(s, p):
    if not p[1]: return [0]*4
    if s.sobe(p, 10):
        if not p[9]: return [p[i] for i in (4,5,6,7)]
        a = s.q[0]; x = 1 if p[2] and p[3] else 0 if not p[2] and not p[3] else None if a is None else a if p[3] else 1 - a
        return [x] + s.q[:3]
Chip('74195', 16, ESTADO((1,2,3,4,5,6,7,9,10), (15,14,13,12,11), 4, f195, lambda q, p: {**{o: b(x) for o, x in zip((15,14,13,12), q)}, 11: None if q[3] is None else b(not q[3])}), nota='deslocador de 4 bits J-/K', clk={10:'K'}, rnd=16)
def f198(s, p):
    if not p[13]: return [0]*8
    if s.sobe(p, 11): return [s.q, [p[2]]+s.q[:7], s.q[1:]+[p[22]], [p[i] for i in (3,5,7,9,15,17,19,21)]][p[1]+2*p[23]]
O198 = (4,6,8,10,14,16,18,20)
Chip('74198', 24, ESTADO((1,2,3,5,7,9,11,13,15,17,19,21,22,23), O198, 8, f198, lambda q, p: {o: b(x) for o, x in zip(O198, q)}), nota='deslocador universal de 8 bits', clk={11:'K'}, rnd=16)
O199 = (4,6,8,10,15,17,19,21)
def f199(s, p):
    if not p[14]: return [0]*8
    if s.sobe(p, 13) and not p[11]:
        if not p[23]: return [p[i] for i in (3,5,7,9,16,18,20,22)]
        a = s.q[0]; x = 1 if p[2] and p[1] else 0 if not p[2] and not p[1] else None if a is None else a if p[1] else 1 - a
        return [x] + s.q[:7]
Chip('74199', 24, ESTADO((1,2,3,5,7,9,11,13,14,16,18,20,22,23), O199, 8, f199, lambda q, p: {o: b(x) for o, x in zip(O199, q)}), nota='deslocador de 8 bits J-/K', clk={13:'K'}, rnd=16)
def f95(s, p):
    if p[6]:
        if s.desce(p, 8): return [p[i] for i in (2,3,4,5)]
    elif s.desce(p, 9): return desl(s.q, p[1])
class M95(M):
    ent = (1,2,3,4,5,6,8,9); sai = (13,12,11,10)
    def zera(s): s.q = [None]*4
    def passo(s, p):
        if s.ant[6] != p[6] and (p[8] or p[9]): s.q = [None]*4     # trocar o modo com clock alto: proibido no datasheet
        r = f95(s, p); s.q = r or s.q; return {o: b(x) for o, x in zip(s.sai, s.q)}
Chip('7495', 14, M95, nota='deslocador de 4 bits', clk={8:'C',9:'C'}, rnd=16)
def f91(s, p):
    if s.sobe(p, 9): return desl(s.q, p[12] and p[11])
Chip('7491', 14, ESTADO((9,11,12), (13,14), 8, f91, lambda q, p: {13: b(q[7]), 14: None if q[7] is None else b(not q[7])}), 10, 5, 'deslocador de 8 bits serie', clk={9:'C'}, rot=lambda: [{12:x,11:1,9:'C'} for x in (1,0,1,1,0,0,1,0,1,1,1,0,0,0,1)] + [{12:1,11:0,9:'C'}]*3 + [{11:1,9:'C'}]*9)
def f96(s, p):
    q = s.q
    if s.sobe(p, 1): q = desl(q, p[9])
    if not p[16]: q = [0]*5
    if p[8]: q = [1 if p[i] else x for i, x in zip((2,3,4,6,7), q)]
    return q
class M96(M):
    ent = (1,2,3,4,6,7,8,9,16); sai = (15,14,13,11,10)
    def zera(s): s.q = [None]*5
    def passo(s, p):
        s.q = f96(s, p)
        if not p[16] and p[8] and any(p[i] for i in (2,3,4,6,7)): s.q = [None]*5     # clear e preset juntos: nao usar
        return {o: b(x) for o, x in zip(s.sai, s.q)}
Chip('7496', 16, M96, 12, 5, 'deslocador de 5 bits', clk={1:'C'}, rot=lambda: [{16:0},{16:1}], rnd=16)
def f178(s, p, clr=None):
    if clr and not p[clr]: return [0]*4
# 594/595/597/589/596
def r595(oe, clr):
    return lambda: [{13:0,10:1,14:0},{10:0},{10:1,12:'C'}] + [{14:x, 11:'C'} for x in (1,0,1,1,0,0,1,0)] + [({12:'C'},'copia para a saida')] + [{14:x, 11:'C'} for x in (0,1,0,0,1,1,0,1)] + [{12:'C'}] + [{14:1,11:'C'},{14:0,11:'C'},{12:'C'}]
def m595(oc_=False, com594=False):
    class X(M):
        ent = (10,11,12,13,14); sai = (15,1,2,3,4,5,6,7,9)
        def zera(s): s.q = [None]*16
        def passo(s, p):
            sr, lt = s.q[:8], s.q[8:]
            sc, rc = s.sobe(p, 11), s.sobe(p, 12)
            if rc: lt = list(sr)
            if sc: sr = desl(sr, p[14])
            if not p[10]: sr = [0]*8
            if com594 and not p[13]: lt = [0]*8
            s.q = sr + lt; z = not com594 and p[13]
            return {**{o: 'Z' if z else (oc(x) if oc_ else b(x)) for o, x in zip((15,1,2,3,4,5,6,7), lt)}, 9: b(sr[7])}
    return X
Chip('74595', 16, m595(), nota='deslocador de 8 bits com latch, 3-state', clk={11:'C',12:'C'}, rot=r595(1,1)); Chip('74596', 16, m595(True), nota='deslocador de 8 bits com latch, coletor aberto', clk={11:'C',12:'C'}, rot=r595(1,1))
Chip('74594', 16, m595(com594=True), nota='deslocador de 8 bits com latch, 2 clears', clk={11:'C',12:'C'}, rot=lambda: [{13:0,10:0},{13:1,10:1}] + r595(0,0)()[3:] )
Chip('74599', 16, type('M599', (m595(com594=True),), dict(passo=lambda s, p, P=m595(com594=True).passo: (lambda r: {o: x if o == 9 else {'H':'Z'}.get(x, x) for o, x in r.items()})(P(s, p)))), nota='deslocador de 8 bits com latch, 2 clears, coletor aberto', clk={11:'C',12:'C'}, rot=CIS['74594'].rot)
D597 = (15,1,2,3,4,5,6,7)
class M597(M):
    ent = (1,2,3,4,5,6,7,10,11,12,13,14,15); sai = (9,)
    def zera(s): s.q = [None]*16
    def passo(s, p):
        sr, lt = s.q[:8], s.q[8:]
        if s.sobe(p, 12): lt = [p[i] for i in D597]
        if not p[13]: sr = list(lt)
        elif s.sobe(p, 11): sr = desl(sr, p[14])
        if not p[10]: sr = [0]*8 if p[13] else [None]*8
        s.q = sr + lt; return {9: b(sr[7])}
Chip('74597', 16, M597, nota='deslocador de 8 bits com latch de entrada', clk={11:'C',12:'C'}, rot=lambda: [{10:0,13:1},{10:1}] + [y for pad, x in ((0b10110010,1),(0b01001101,0)) for y in [({**kv(D597,pad),14:x},''),{12:'C'},{13:0},{13:1}] + [{11:'C'}]*9])
class M589(M):
    ent = (1,2,3,4,5,6,7,10,11,12,13,14,15); sai = (9,)
    def zera(s): s.q = [None]*16
    def passo(s, p):
        sr, lt = s.q[:8], s.q[8:]
        if s.sobe(p, 12): lt = [p[i] for i in D597]
        if not p[13]: sr = list(lt)
        elif s.sobe(p, 11): sr = desl(sr, p[14])
        s.q = sr + lt; return {9: 'Z' if p[10] else b(sr[7])}
Chip('74589', 16, M589, nota='deslocador de 8 bits com latch de entrada, 3-state', clk={11:'C',12:'C'}, rot=lambda: [{10:0,13:1}] + [y for pad, x in ((0b10110010,1),(0b01001101,0)) for y in [({**kv(D597,pad),14:x},''),{12:'C'},{13:0},{13:1}] + [{11:'C'}]*9] + [{10:1},{10:0}])
class M590(M):
    ent = (10,11,12,13,14); sai = (15,1,2,3,4,5,6,7,9); O = staticmethod(b)
    def zera(s): s.n = s.r = None
    def passo(s, p):
        if s.sobe(p, 13): s.r = s.n
        if s.sobe(p, 11) and not p[12] and s.n is not None: s.n = (s.n+1) % 256
        if not p[10]: s.n = 0
        return {**({o: 'Z' for o in s.sai[:8]} if p[14] else {o: None if s.r is None else s.O(s.r >> k & 1) for k, o in enumerate(s.sai[:8])}), 9: None if s.n is None else b(s.n != 255)}
def r590(): return [{10:0,12:0,14:0},{10:1},{13:'C'}] + [y for k in range(270) for y in ([{11:'C'}] + ([{13:'C'}] if k < 18 or k in (30,31,32,62,63,64,126,127,128,190,191,254,255,256) else []))] + [{12:1},{11:'C'},{13:'C'},{12:0},{14:1},{14:0}]
Chip('74590', 16, M590, nota='contador de 8 bits com registro, 3-state', clk={11:'C',13:'C'}, rot=r590, vmax=400); Chip('74591', 16, type('M591', (M590,), dict(O=staticmethod(oc))), nota='contador de 8 bits com registro, coletor aberto', clk={11:'C',13:'C'}, rot=r590, vmax=400)
