from fab import *
AND, OR = E_, OU
NAND, NOR = nao(E_), nao(OU)
XOR = lambda a, c: a != c
U = dict(ttl=False, fam='4000')
T4 = ((9,1,2,8),(6,3,4,5),(10,11,12,13)); D4 = ((1,2,3,4,5),(13,9,10,11,12)); H8 = (2,3,4,5,9,10,11,12)
for nome, l, f, t in (('4001',K4,NOR,'4 NOR de 2'),('4011',K4,NAND,'4 NAND de 2'),('4030',K4,XOR,'4 XOR de 2'),('4070',K4,XOR,'4 XOR de 2'),('4071',K4,OR,'4 OR de 2'),('4077',K4,lambda a,c: a==c,'4 XNOR de 2'),('4081',K4,AND,'4 AND de 2'),('4093',K4,NAND,'4 NAND de 2, Schmitt'),
  ('4023',T4,NAND,'3 NAND de 3'),('4025',T4,NOR,'3 NOR de 3'),('4073',T4,AND,'3 AND de 3'),('4075',T4,OR,'3 OR de 3'),('4002',D4,NOR,'2 NOR de 4'),('4012',D4,NAND,'2 NAND de 4'),('4072',D4,OR,'2 OR de 4'),('4082',D4,AND,'2 AND de 4'),
  ('4069',I6,lambda a: not a,'6 inversores'),('40106',I6,lambda a: not a,'6 inversores Schmitt'),('4584',I6,lambda a: not a,'6 inversores Schmitt')): porta(nome, 14, l, f, nota=t, **U)
C('4507', 14, [i for g in K4 for i in g[1:]], {o: (lambda p, a=a, c=c: b(p[a] != p[c])) for o, a, c in K4}, '4 XOR de 2', **U)
C('4000', 14, (3,4,5,8,11,12,13), {6: lambda p: b(not (p[3] or p[4] or p[5])), 10: lambda p: b(not (p[11] or p[12] or p[13])), 9: lambda p: b(not p[8])}, '2 NOR de 3 e 1 inversor', **U)
C('4068', 14, H8, {13: lambda p: b(not all(p[i] for i in H8))}, 'NAND de 8 (saida AND do pino 1 nao conferida)', **U)
C('4078', 14, H8, {13: lambda p: b(not any(p[i] for i in H8))}, 'NOR de 8 (saida OR do pino 1 nao conferida)', **U)
I49 = ((2,3),(4,5),(6,7),(10,9),(12,11),(15,14))
for nome, inv, v, t in (('4049',1,1,'6 inversores'),('4050',0,1,'6 buffers'),('4009',1,(1,16),'6 inversores'),('4010',0,(1,16),'6 buffers')): porta(nome, 16, I49, lambda a, inv=inv: a != inv, nota=t, g=8, v=v, **U)
C('4041', 14, (3,6,10,13), {o: (lambda p, i=i, inv=inv: b(p[i] != inv)) for o, i, inv in ((1,3,0),(2,3,1),(4,6,0),(5,6,1),(8,10,0),(9,10,1),(11,13,0),(12,13,1))}, '4 buffers com saida direta e invertida', **U)
C('4572', 16, (2,4,6,7,10,12,14,15), {1: lambda p: b(not p[2]), 3: lambda p: b(not p[4]), 5: lambda p: b(not (p[6] or p[7])), 9: lambda p: b(not p[10]), 11: lambda p: b(not p[12]), 13: lambda p: b(not (p[14] and p[15]))}, '4 inversores, 1 NOR e 1 NAND', **U)
C('4085', 14, (1,2,5,6,8,9,10,11,12,13), {3: lambda p: b(not (p[1] and p[2] or p[12] and p[13] or p[10])), 4: lambda p: b(not (p[5] and p[6] or p[8] and p[9] or p[11]))}, '2 AND-OR-INV 2x2 com inibicao', **U)
C('4086', 14, (1,2,5,6,8,9,10,11,12,13), {3: lambda p: b(not (p[1] and p[2] or p[5] and p[6] or p[8] and p[9] or p[12] and p[13] or p[10] or not p[11]))}, 'AND-OR-INV 4x2 expansivel', **U)
C('4019', 16, (1,2,3,4,5,6,7,9,14,15), {o: (lambda p, a=a, c=c: b(p[9] and p[a] or p[14] and p[c])) for o, a, c in ((10,6,7),(11,4,5),(12,2,3),(13,15,1))}, '4 AND-OR 2x2', **U)
C('4519', 16, (1,2,3,4,5,6,7,9,14,15), {o: (lambda p, a=a, c=c: b((p[9] and p[a]) != (p[14] and p[c]) if 1 else 0)) for o, a, c in ()} or {o: (lambda p, a=a, c=c: b((p[a] and p[9]) != (p[c] and p[14])) if not (p[9] and p[14]) else b(p[a] == p[c])) for o, a, c in ((10,6,7),(11,4,5),(12,2,3),(13,15,1))}, '4 mux 2x1 / XNOR', **U)
def soma(nome, A_, B_, c0, S_, co, t):
    f = lambda p: num(p, A_) + num(p, B_) + p[c0]
    C(nome, 16, tuple(A_)+tuple(B_)+(c0,), {**{o: (lambda p, j=j: b(f(p) >> j & 1)) for j, o in enumerate(S_)}, co: lambda p: b(f(p) >> 4 & 1)}, t, rnd=50, **U)
soma('4008', (7,5,3,1), (6,4,2,15), 9, (10,11,12,13), 14, 'somador de 4 bits')
def cmpr(nome, A_, B_, l, e, g, ol, oe, og, t, **k):
    def f(p):
        a, c = num(p, A_), num(p, B_); return (a > c, a == c, a < c) if a != c else (p[g], p[e], p[l]) if (p[g]+p[e]+p[l]) == 1 else (None,)*3
    C(nome, 16, tuple(A_)+tuple(B_)+(l,e,g), {og: lambda p: b(f(p)[0]), oe: lambda p: b(f(p)[1]), ol: lambda p: b(f(p)[2])}, t, rnd=60, sel=(l,e,g), **{**U, **k})
cmpr('4063', (10,12,13,15), (9,11,14,1), 2, 3, 4, 7, 6, 5, 'comparador de 4 bits')
def f4585(p):
    a, c = num(p, (10,7,2,15)), num(p, (11,9,1,14))
    if a != c: return a > c, False, a < c
    if p[4] + p[5] + p[6] != 1: return (None,)*3            # combinacoes de cascata que nao acontecem na pratica
    return p[4], p[6], p[5]
C('4585', 16, (10,7,2,15,11,9,1,14,4,5,6), {13: lambda p: b(f4585(p)[0]), 3: lambda p: b(f4585(p)[1]), 12: lambda p: b(f4585(p)[2])}, 'comparador de 4 bits', rnd=60, sel=(4,5,6), **U)
# flip-flops e latches
import t74b as _b
def ff(nome, n, canais, t, pol='C', g=None, v=None, **k): Chip(nome, n, FF(canais, **k), g, v, t, clk={i: pol for i in {c['ck'] for c in canais}}, rnd=12, **U)
ff('4013', 14, [dict(ck=3,d=5,clr=4,pr=6,q=1,nq=2),dict(ck=11,d=9,clr=10,pr=8,q=13,nq=12)], '2 flip-flops D', ba=1)
ff('4027', 16, [dict(ck=3,j=6,k=5,clr=4,pr=7,q=1,nq=2),dict(ck=13,j=10,k=11,clr=12,pr=9,q=15,nq=14)], '2 flip-flops JK', ba=1)
for nome, nk, t in (('4095',0,'flip-flop JK com portas'),('4096',1,'flip-flop JK com portas, J3 e K3 invertidas')):
    X = FF([dict(ck=12,j=(3,4,5),k=(9,10,11),clr=2,pr=13,q=8,nq=6)], ba=1, ambos=None, jf=(lambda p, nk=nk: p[3] and p[4] and p[5] != nk, lambda p, nk=nk: p[10] and p[11] and p[9] != nk)); Chip(nome, 14, X, nota=t, clk={12:'C'}, rnd=12, **U)
def L42():
    par = ((4,2,3),(7,10,9),(13,11,12),(14,1,15))
    return ESTADO((4,5,6,7,13,14), tuple(o for g in par for o in g[1:]), 4, lambda s, p: [p[g[0]] for g in par] if p[5] == p[6] else None, lambda q, p: {o: None if x is None else b(x != k) for g, x in zip(par, q) for k, o in enumerate(g[1:])})
Chip('4042', 16, L42(), nota='4 latches D', **U)
class M43(M):
    ent = (3,4,5,6,7,11,12,14,15); sai = (1,2,9,10); L = ((2,4,3),(9,6,7),(10,12,11),(1,14,15)); at = 1
    def zera(s): s.q = [None]*4
    def passo(s, p):
        r = {}
        for k, (o, st, rs) in enumerate(s.L):
            S_, R_ = p[st] == s.at, p[rs] == s.at
            if S_ and R_: x = b(s.at); s.q[k] = None
            else:
                if S_: s.q[k] = 1
                elif R_: s.q[k] = 0
                x = b(s.q[k])
            r[o] = x if p[5] else 'Z'
        return r
Chip('4043', 16, M43, nota='4 latches SR (NOR), 3-state', **U)
Chip('4044', 16, type('M44', (M43,), dict(ent=(3,4,5,6,7,11,12,14,15), sai=(1,9,10,13), L=((13,3,4),(9,7,6),(10,11,12),(1,15,14)), at=0)), nota='4 latches SR (NAND), 3-state', parado={i:1 for i in (3,4,6,7,11,12,14,15)}, **U)
def reg(nome, n, pares, ck, t, **k): Chip(nome, n, REG(pares, ck, **k), nota=t, clk={} if k.get('latch') is not None else {ck:'C'}, rnd=8, **U)
reg('4076', 16, _b.REG and ((14,3),(13,4),(12,5),(11,6)), 7, '4 flip-flops D, 3-state', clr=15, cla=1, en=(9,10), oe=((1,0),(2,0)))
reg('40174', 16, _b.H6, 9, '6 flip-flops D com clear', clr=1); reg('4174', 16, _b.H6, 9, '6 flip-flops D com clear', clr=1); reg('40175', 16, _b.F4, 9, '4 flip-flops D com clear', clr=1); reg('4175', 16, _b.F4, 9, '4 flip-flops D com clear', clr=1)
reg('40374', 20, _b.Q8, 11, '8 flip-flops D, 3-state', oe=((1,0),)); reg('40373', 20, _b.Q8, 11, '8 latches, 3-state', oe=((1,0),), latch=1)
class M4508(M):
    ent = (1,2,3,4,6,8,10,13,14,15,16,18,20,22); sai = (5,7,9,11,17,19,21,23); G = ((1,2,3,(4,6,8,10),(5,7,9,11)),(13,14,15,(16,18,20,22),(17,19,21,23)))
    def zera(s): s.q = [None]*8
    def passo(s, p):
        r = {}
        for k, (cl, st, oe, D_, Q_) in enumerate(s.G):
            if p[st]: s.q[4*k:4*k+4] = [p[i] for i in D_]
            if p[cl]: s.q[4*k:4*k+4] = [0]*4
            for o, x in zip(Q_, s.q[4*k:4*k+4]): r[o] = 'Z' if p[oe] else b(x)
        return r
Chip('4508', 24, M4508, nota='2 latches de 4 bits, 3-state', **U)
Chip('4099', 16, _b.L259(0,(9,10,11,12,13,14,15,1),(5,6,7),3,4,2,0,1), nota='latch enderecavel de 8 bits', rot=_b.r259((5,6,7),3,4,2,0,1), **U)
Chip('4724', 16, _b.L259(clr=15,ca=1), nota='latch enderecavel de 8 bits', rot=_b.r259((1,2,3),13,14,15,0,1), **U)
# contadores
def johnson(nome, n, sais, co, t):
    N_ = len(sais)
    def f(s, p, x):
        if (s.sobe(p, 14) and not p[13]) or (s.desce(p, 13) and p[14]): x = mais(x, N_)
        return 0 if p[15] else x
    Chip(nome, 16, CNT((13,14,15), tuple(sais)+(co,), f, lambda x, p: {**{o: None if x is None else b(x == k) for k, o in enumerate(sais)}, co: None if x is None else b(x < N_//2)}), nota=t, clk={14:'C'}, rot=lambda: [{15:1,13:0},{15:0}] + [({14:'C'},f'conta {k%N_}') for k in range(1,N_+3)] + [{13:1},{14:'C'},{14:1},{13:0},{14:0},{15:1},{15:0}], **U)
johnson('4017', 10, (3,2,4,7,10,1,5,6,9,11), 12, 'contador decada decodificado'); johnson('4022', 8, (2,1,3,7,11,4,5,10), 12, 'contador por 8 decodificado')
def binr(nome, n, ck, rs, saidas, t, puls, pol='C', alta=(), desce=True, **k):           # contador de reducao: saidas = {estagio: pino}
    top = max(e for e in saidas)
    vis = [e for e in saidas if (1 << e) <= puls * 2]
    X = CNT((ck, rs), tuple(saidas.values()), lambda s, p, x: 0 if p[rs] else (mais(x, 1 << (top+1)) if (s.desce if desce else s.sobe)(p, ck) else x), lambda x, p: {o: None if x is None else b(x >> e & 1) for e, o in saidas.items()})
    Chip(nome, n, X, nota=t, clk={ck:'C'}, rot=lambda: [{rs:1},{rs:0}] + [{ck:'C'}]*puls + [{rs:1},{rs:0}] + [{ck:'C'}]*3, vmax=puls+40, **{**U, **k})
binr('4024', 14, 1, 2, dict(zip(range(7), (12,11,9,6,5,4,3))), 'contador binario de 7 estagios', 130)
binr('4040', 16, 10, 11, dict(zip(range(12), (9,7,6,5,3,2,4,13,12,14,15,1))), 'contador binario de 12 estagios; os 2 ultimos so em zero', 600)
binr('4020', 16, 10, 11, {0:9,3:7,4:5,5:4,6:6,7:13,8:12,9:14,10:15,11:1,12:2,13:3}, 'contador binario de 14 estagios; os 4 ultimos so em zero', 600)
def f4029(s, p, n):
    m = 16 if p[9] else 10
    if s.sobe(p, 15) and not p[5]: n = mais(n, m, 1 if p[10] else -1)
    return num(p, (4,12,13,3)) if p[1] else n
def o4029(n, p):
    m = 16 if p[9] else 10; return {**bits(n, (6,11,14,2)), 7: 'H' if p[5] else None if n is None or n >= m else b(n != (m-1 if p[10] else 0))}
Chip('4029', 16, CNT((1,3,4,5,9,10,12,13,15), (6,11,14,2,7), f4029, o4029), nota='contador sobe/desce, binario ou decada', clk={15:'K'}, rot=lambda: [y for m in (1,0) for y in [{9:m,10:1,5:0,15:1,1:1,3:0,4:0,12:0,13:0},{1:0}] + [{15:'K'}]*(17 if m else 11) + [{10:0}] + [{15:'K'}]*(18 if m else 12)], **U)
def c4510(mod):
    def f(s, p, n):
        if s.sobe(p, 15) and not p[5]: n = mais(n, mod, 1 if p[10] else -1)
        if p[1]: n = num(p, (4,12,13,3))
        return 0 if p[9] else n
    return CNT((1,3,4,5,9,10,12,13,15), (6,11,14,2,7), f, lambda n, p: {**bits(n, (6,11,14,2)), 7: 'H' if p[5] else None if n is None or n >= mod else b(n != (mod-1 if p[10] else 0))})
for nome, mod, t in (('4510',10,'contador decada sobe/desce'),('4516',16,'contador de 4 bits sobe/desce')): Chip(nome, 16, c4510(mod), nota=t, clk={15:'K'}, rot=lambda mod=mod: [{9:1,10:1,5:0,15:1},{9:0}] + [{15:'K'}]*(mod+1) + [{10:0}] + [{15:'K'}]*(mod+2), **U)
class M4518(M):
    ent = (1,2,7,9,10,15); sai = (3,4,5,6,11,12,13,14); mod = 10
    def zera(s): s.n = [None]*2
    def passo(s, p):
        r = {}
        for k, (c, e, rs, q) in enumerate(((1,2,7,(3,4,5,6)),(9,10,15,(11,12,13,14)))):
            if (s.sobe(p, c) and p[e]) or (s.desce(p, e) and not p[c]): s.n[k] = mais(s.n[k], s.mod)
            if p[rs]: s.n[k] = 0
            r.update(bits(s.n[k], q))
        return r
for nome, m, t in (('4518',10,'2 contadores decada'),('4520',16,'2 contadores de 4 bits')): Chip(nome, 16, type('X', (M4518,), dict(mod=m)), nota=t, clk={1:'C',9:'C'}, rot=lambda m=m: [{7:1,15:1,2:1,10:1},{7:0,15:0}] + [{1:'C'}]*(m+2) + [{9:'C'}]*(m+3) + [({2:0},'descida do enable tambem conta'),{1:'C'},{2:1},{10:0},{9:'C'},{10:1}], **U)
for nome, base in (('40160','74160'),('40161','74161'),('40162','74162'),('40163','74163'),('40192','74192'),('40193','74193'),('40194','74194'),('40195','74195'),('4160','74160'),('4161','74161'),('4162','74162'),('4163','74163'),('4194','74194')):
    c = CIS[base]; Chip(nome, c.n, c.mod, c.g, c.v, c.nota, clk=c.clk, rot=c.rot, rnd=c.rnd, **U)
class M40102(M):
    bcd = True; ent = (1,2,3,4,5,6,7,9,10,11,12,13,15); sai = (14,)
    def zera(s): s.n = None
    def passo(s, p):
        d = num(p, (4,5,6,7,10,11,12,13)); d = (d >> 4)*10 + (d & 15) if s.bcd else d; mx = 99 if s.bcd else 255
        if s.sobe(p, 1):
            if not p[15]: s.n = d
            elif not p[3] and s.n is not None: s.n = mx if s.n == 0 else s.n - 1
        if not p[9]: s.n = d
        if not p[2]: s.n = mx
        if s.n is not None and s.n > mx: s.n = None
        return {14: 'H' if p[3] else None if s.n is None else b(s.n != 0)}
def r402(vals): return lambda: [{2:0,9:1,15:1,3:0},{2:1}] + [y for x in vals for y in [({9:0,**kv((4,5,6,7,10,11,12,13),x)},f'carrega {x:02X}'),{9:1}] + [{1:'C'}]*(min((x>>4)*10+(x&15), 30)+1)] + [({9:0,**kv((4,5,6,7,10,11,12,13),0x40)},'carrega 40'),kv((4,5,6,7,10,11,12,13),0x80),kv((4,5,6,7,10,11,12,13),0),{9:1}] + [({15:0,**kv((4,5,6,7,10,11,12,13),2)},'carga sincrona'),{1:'C'},{15:1},{1:'C'},{1:'C'},{1:'C'},{3:1},{3:0}]
Chip('40102', 16, M40102, nota='contador regressivo de 2 decadas', clk={1:'C'}, rot=r402((1,2,4,8,0x10,0x20)), rnd=20, **U)
Chip('40103', 16, type('M40103', (M40102,), dict(bcd=False)), nota='contador regressivo de 8 bits', clk={1:'C'}, rot=lambda: [{2:0,9:1,15:1,3:0},{2:1}] + [y for x in (1,2,4,8,16,32) for y in [({9:0,**kv((4,5,6,7,10,11,12,13),x)},f'carrega {x}'),{9:1}] + [{1:'C'}]*(x+1)] + [({9:0,**kv((4,5,6,7,10,11,12,13),64)},'carrega 64'),kv((4,5,6,7,10,11,12,13),128),({**kv((4,5,6,7,10,11,12,13),0)},'carrega 0'),{9:1}] + [({15:0,**kv((4,5,6,7,10,11,12,13),2)},'carga sincrona'),{1:'C'},{15:1},{1:'C'},{1:'C'},{1:'C'},{3:1},{3:0}], rnd=20, **U)
# deslocadores
P21 = (7,6,5,4,13,14,15,1)
def sr21(sinc):
    class X(M):
        ent = P21+(9,10,11); sai = (2,12,3)
        def zera(s): s.q = [None]*8
        def passo(s, p):
            if sinc:
                if s.sobe(p, 10): s.q = [p[i] for i in P21] if p[9] else desl(s.q, p[11])
            else:
                if s.sobe(p, 10) and not p[9]: s.q = desl(s.q, p[11])
                if p[9]: s.q = [p[i] for i in P21]
            return {o: b(s.q[k]) for o, k in ((2,5),(12,6),(3,7))}
    return X
for nome, si, t in (('4014',1,'deslocador de 8 bits, carga sincrona'),('4021',0,'deslocador de 8 bits, carga assincrona')):
    Chip(nome, 16, sr21(si), nota=t, clk={10:'C'}, rot=lambda: [y for pad in (0b10110010,0b01001101) for y in [({9:1,11:pad&1,**kv(P21,pad)},'carrega'),{10:'C'},{9:0}] + [{10:'C'}]*9], **U)
class M4015(M):
    ent = (1,6,7,9,14,15); sai = (2,3,4,5,10,11,12,13)
    def zera(s): s.q = [None]*8
    def passo(s, p):
        r = {}
        for k, (c, d, rs, q) in enumerate(((9,7,6,(5,4,3,10)),(1,15,14,(13,12,11,2)))):
            x = s.q[4*k:4*k+4]
            if s.sobe(p, c): x = desl(x, p[d])
            if p[rs]: x = [0]*4
            s.q[4*k:4*k+4] = x; r.update({o: b(y) for o, y in zip(q, x)})
        return r
Chip('4015', 16, M4015, nota='2 deslocadores de 4 bits', clk={9:'C',1:'C'}, rnd=16, **U)
class M4006(M):
    ent = (1,3,4,5,6); sai = (8,9,10,11,12,13)
    def zera(s): s.q = [None]*18
    def passo(s, p):
        if s.desce(p, 3):
            q = s.q; n = [p[1]]+q[0:3]+[p[4]]+q[4:8]+[p[5]]+q[9:12]+[p[6]]+q[13:17]; s.q = n
        return {13: b(s.q[3]), 11: b(s.q[7]), 12: b(s.q[8]), 10: b(s.q[12]), 8: b(s.q[16]), 9: b(s.q[17])}
Chip('4006', 14, M4006, nota='deslocador de 18 estagios (4+5+4+5)', clk={3:'C'}, rnd=30, vmax=150, **U)
class M4094(M):
    ent = (1,2,3,15); sai = (4,5,6,7,14,13,12,11,9,10)
    def zera(s): s.q = [None]*17
    def passo(s, p):
        sr, lt, e = s.q[:8], s.q[8:16], s.q[16]
        if s.sobe(p, 3): sr = desl(sr, p[2])
        if s.desce(p, 3): e = sr[7]
        if p[1]: lt = list(sr)
        s.q = sr+lt+[e]; return {**{o: b(x) if p[15] else 'Z' for o, x in zip(s.sai[:8], lt)}, 9: b(sr[7]), 10: b(e)}
Chip('4094', 16, M4094, nota='deslocador de 8 bits com latch, 3-state', clk={3:'C'}, rot=lambda: [{1:1,15:1}] + [{2:x,3:'C'} for x in (1,0,1,1,0,0,1,0,1,1)] + [({1:0},'trava')] + [{2:x,3:'C'} for x in (0,1,0,0,1,1,0,1)] + [{1:1},{15:0},{15:1},{3:1},{3:0}], **U)
def f4035(s, p):
    if p[5]: return [0]*4
    if s.sobe(p, 6):
        if p[7]: return [p[i] for i in (9,10,11,12)]
        a = s.q[0]; x = 1 if p[4] and p[3] else 0 if not p[4] and not p[3] else None if a is None else a if p[3] else 1-a
        return [x]+s.q[:3]
Chip('4035', 16, ESTADO((2,3,4,5,6,7,9,10,11,12), (1,15,14,13), 4, f4035, lambda q, p: {o: None if x is None else b(x == p[2]) for o, x in zip((1,15,14,13), q)}), nota='deslocador de 4 bits J-/K, saida direta ou invertida', clk={6:'C'}, rnd=16, **U)
# decodificadores, mux
def dec28(p): return num(p, (10,13,12,11))
C('4028', 16, (10,11,12,13), {o: (lambda p, k=k: b(dec28(p) == k)) for k, o in enumerate((3,14,2,15,1,6,7,4,9,5))}, 'BCD para decimal', **U)
O14 = (11,9,10,8,7,6,5,4,18,17,20,19,14,13,16,15)
for nome, inv, t in (('4514',0,'decodificador 4x16 com latch'),('4515',1,'decodificador 4x16 com latch, saida invertida')):
    Chip(nome, 24, ESTADO((1,2,3,21,22,23), O14, 4, lambda s, p: [p[i] for i in (2,3,21,22)] if p[1] else None, lambda q, p, inv=inv: {o: b(inv) if p[23] else None if None in q else b((sum(x << j for j, x in enumerate(q)) == k) != inv) for k, o in enumerate(O14)}), nota=t, rot=lambda: [({1:1,23:0,**kv((2,3,21,22),x)},'') for x in range(16)] + [{1:0},{2:0,22:0},{23:1},{23:0}], **U)
for nome, inv, t in (('4555',0,'2 decodificadores 2x4'),('4556',1,'2 decodificadores 2x4, saida invertida')):
    C(nome, 16, (1,2,3,13,14,15), {**{4+k: (lambda p, k=k, inv=inv: b((not p[1] and p[2]+2*p[3] == k) != inv)) for k in range(4)}, **{12-k: (lambda p, k=k, inv=inv: b((not p[15] and p[14]+2*p[13] == k) != inv)) for k in range(4)}}, t, **U)
D12 = (1,2,3,4,5,6,7,9)
C('4512', 16, D12+(10,11,12,13,15), {14: lambda p: 'Z' if p[15] else 'L' if p[10] else b(p[D12[num(p, (11,12,13))]])}, 'mux 8x1, 3-state', sel=(11,12,13,10,15), **U)
C('4539', 16, (1,2,3,4,5,6,10,11,12,13,14,15), {7: lambda p: b(not p[1] and p[(6,5,4,3)[p[14]+2*p[2]]]), 9: lambda p: b(not p[15] and p[(10,11,12,13)[p[14]+2*p[2]]])}, '2 mux 4x1', sel=(14,2,1,15), **U)
C('40257', 16, (1,2,3,5,6,10,11,13,14,15), {o: (lambda p, a=a, c=c: 'Z' if p[15] else b(p[c if p[1] else a])) for o, a, c in ((4,2,3),(7,5,6),(9,11,10),(12,14,13))}, '4 mux 2x1, 3-state', sel=(1,15), **U)
C('4503', 16, (1,2,4,6,10,12,14,15), {o: (lambda p, i=i, g=g: 'Z' if p[g] else b(p[i])) for o, i, g in ((3,2,1),(5,4,1),(7,6,1),(9,10,1),(11,12,15),(13,14,15))}, '6 buffers 3-state, 4+2', **U)
C('4502', 16, (1,3,4,6,10,12,13,15), {o: (lambda p, i=i: 'Z' if p[4] else b(not p[12] and not p[i])) for o, i in ((5,3),(2,1),(7,6),(9,10),(11,13),(14,15))}, '6 inversores com strobe, 3-state', **U)
E32 = (10,11,12,13,1,2,3,4)
def p32(p):
    if not p[5]: return None
    n = -1
    for k, i in enumerate(E32):
        if p[i]: n = k
    return n
C('4532', 16, E32+(5,), {**{o: (lambda p, k=k: (lambda n: b(n is not None and n >= 0 and n >> k & 1))(p32(p))) for k, o in enumerate((9,7,6))}, 14: lambda p: b((lambda n: n is not None and n >= 0)(p32(p))), 15: lambda p: b(p32(p) == -1)}, 'codificador de prioridade de 8 bits', rnd=40, **U)
C('4531', 16, (1,2,3,4,5,6,7,10,11,12,13,14,15), {9: lambda p: b(sum(p.values()) & 1)}, 'paridade de 13 bits', rnd=30, **U)
# 7 segmentos com latch
SEG = {0:'abcdef',1:'bc',2:'abdeg',3:'abcdg',4:'bcfg',5:'acdfg',6:'cdefg',7:'abc',8:'abcdefg',9:'abcfg'}
class M4511(M):
    ent = (1,2,3,4,5,6,7); sai = (13,12,11,10,9,15,14)
    def zera(s): s.q = [None]*4
    def passo(s, p):
        if not p[5]: s.q = [p[i] for i in (7,1,2,6)]
        if not p[3]: return dict.fromkeys(s.sai, 'H')
        if not p[4]: return dict.fromkeys(s.sai, 'L')
        if None in s.q: return dict.fromkeys(s.sai)
        n = sum(x << k for k, x in enumerate(s.q)); return {o: b(c in SEG.get(n, '')) for c, o in zip('abcdefg', s.sai)}
r4511 = lambda: [({3:1,4:1,5:0,**kv((7,1,2,6),x)},f'{x}') for x in range(16)] + [{**kv((7,1,2,6),5)},({5:1},'trava em 5'),{7:0,2:0},({4:0},'apaga'),({3:0},'teste vence'),{4:1},{3:1}]
Chip('4511', 16, M4511, nota='BCD para 7 segmentos com latch, saida alta', rot=r4511, **U)
class M4543(M):
    ent = (1,2,3,4,5,6,7); sai = (9,10,11,12,13,15,14)
    def zera(s): s.q = [None]*4
    def passo(s, p):
        if p[1]: s.q = [p[i] for i in (5,3,2,4)]
        T = {**SEG, 6:'acdefg', 9:'abcdfg'}
        if p[7]: return dict.fromkeys(s.sai, b(p[6]))
        if None in s.q: return dict.fromkeys(s.sai)
        n = sum(x << k for k, x in enumerate(s.q)); return {o: b((c in T.get(n, '')) != p[6]) for c, o in zip('abcdefg', s.sai)}
Chip('4543', 16, M4543, nota='BCD para 7 segmentos com latch, para LCD', rot=lambda: [({1:1,7:0,6:ph,**kv((5,3,2,4),x)},'') for ph in (0,1) for x in range(16)] + [{1:0},{5:0},{7:1},{6:0},{7:0}], **U)
# chaves analogicas usadas como logica: entra por um lado, le do outro
C('4066', 14, (1,4,8,11,13,5,6,12), {o: (lambda p, i=i, c=c: b(p[i]) if p[c] else 'Z') for o, i, c in ((2,1,13),(3,4,5),(9,8,6),(10,11,12))}, '4 chaves analogicas (testadas num sentido)', **U)
C('4016', 14, (1,4,8,11,13,5,6,12), {o: (lambda p, i=i, c=c: b(p[i]) if p[c] else 'Z') for o, i, c in ((2,1,13),(3,4,5),(9,8,6),(10,11,12))}, '4 chaves analogicas (testadas num sentido)', **U)
X51 = (13,14,15,12,1,5,2,4)
C('4051', 16, X51+(6,9,10,11), {3: lambda p: 'Z' if p[6] else b(p[X51[num(p, (11,10,9))]])}, 'mux analogico 8x1; VEE em GND', g=(7,8), sel=(11,10,9,6), **U)
C('4052', 16, (12,14,15,11,1,5,2,4,6,9,10), {13: lambda p: 'Z' if p[6] else b(p[(12,14,15,11)[p[10]+2*p[9]]]), 3: lambda p: 'Z' if p[6] else b(p[(1,5,2,4)[p[10]+2*p[9]]])}, '2 mux analogicos 4x1; VEE em GND', g=(7,8), sel=(10,9,6), **U)
C('4053', 16, (12,13,2,1,5,3,6,9,10,11), {14: lambda p: 'Z' if p[6] else b(p[13 if p[11] else 12]), 15: lambda p: 'Z' if p[6] else b(p[1 if p[10] else 2]), 4: lambda p: 'Z' if p[6] else b(p[3 if p[9] else 5])}, '3 chaves analogicas 2x1; VEE em GND', g=(7,8), sel=(9,10,11,6), **U)
X67 = (9,8,7,6,5,4,3,2,23,22,21,20,19,18,17,16)
C('4067', 24, X67+(10,11,13,14,15), {1: lambda p: 'Z' if p[15] else b(p[X67[num(p, (10,11,14,13))]])}, 'mux analogico 16x1', sel=(10,11,13,14,15), **U)
C('4097', 24, X67+(10,11,13,14), {1: lambda p: 'Z' if p[13] else b(p[X67[num(p, (10,11,14))]]), 17 if 0 else 1: lambda p: 'Z' if p[13] else b(p[X67[num(p, (10,11,14))]])}, 'dois mux 8x1 (so o X)', sel=(10,11,13,14), **U) if 0 else None
for nome, f, t in (('40240',1,'8 buffers inversores 3-state'),('40244',0,'8 buffers 3-state')):
    C(nome, 20, (1,2,4,6,8,11,13,15,17,19), {o: (lambda p, i=i, g=g, f=f: 'Z' if p[g] else b(p[i] != f)) for o, i, g in ((18,2,1),(16,4,1),(14,6,1),(12,8,1),(9,11,19),(7,13,19),(5,15,19),(3,17,19))}, t, **U)
C('40107', 8, (1,2,6,7), {3: lambda p: oc(not (p[1] and p[2])), 5: lambda p: oc(not (p[6] and p[7]))}, '2 NAND de 2, dreno aberto', **U)
C('4048', 16, (2,3,4,5,6,7,9,10,11,12,13,14,15), {1: lambda p: f48(p)}, 'porta de 8 entradas programavel, 3-state', sel=(2,7,9,10), rnd=60, **U)
def f48(p):
    if not p[2]: return 'Z'
    a, c, x = [p[i] for i in (14,13,12,11)], [p[i] for i in (3,4,5,6)], p[15]; ka, kb, kc = p[10], p[7], p[9]
    # tabela: Ka Kb Kc = 000 NOR, 001 OR, 010 OR/AND, 011 OR/NAND, 100 AND, 101 NAND, 110 AND/NOR, 111 AND/OR
    if not ka and not kb: r = any(a+c+[x])
    elif not ka: r = any(a) and any(c) and not 0 and True
    elif not kb: r = all(a+c)
    else: r = all(a) or all(c)
    if x: return None
    n = {(0,0,0):1,(0,0,1):0,(0,1,0):0,(0,1,1):1,(1,0,0):0,(1,0,1):1,(1,1,0):1,(1,1,1):0}[(ka,kb,kc)]
    return b(r != n)
