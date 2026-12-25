from fab import *
from t74b import reg, ff, JK
def trans(nome, n, pares, ctl, f, t, inv=False, saida=b, **k):
    X = BUS(pares, ctl, f, inv, saida); A = set(a for a, _ in pares); BB = set(x for _, x in pares)
    Chip(nome, n, X, nota=t, bus=lambda p: A if f(p) == 'AB' else BB if f(p) == 'BA' else A if f(p) is None else (), ctl=ctl, vmax=160, **k)
P245 = tuple((i, 20-i) for i in range(2, 10)); f245 = lambda p: None if p[19] else 'AB' if p[1] else 'BA'
for nome, inv, s, t in (('74245',0,b,'transceptor de 8 bits'),('74645',0,b,'transceptor de 8 bits'),('74640',1,b,'transceptor de 8 bits inversor'),('74641',0,oc,'transceptor de 8 bits, coletor aberto'),('74642',1,oc,'transceptor de 8 bits inversor, coletor aberto')): trans(nome, 20, P245, (1,19), f245, t, inv, s)
def mix(nome, invAB, invBA, sAB, sBA, t, pares=P245, ctl=(1,19), f=f245, n=20, **kw):
    class X(BUS(pares, ctl, f)):
        def passo(s, p):
            d = f(p); r = {}
            for a, c in pares:
                if d == 'AB': r[c] = None if p[a] is None else sAB(p[a] != invAB); r[a] = None
                elif d == 'BA': r[a] = None if p[c] is None else sBA(p[c] != invBA); r[c] = None
                else: r[a] = r[c] = 'Z' if d is None else None
            return r
    A = set(a for a, _ in pares); BB = set(x for _, x in pares)
    Chip(nome, n, X, nota=t, bus=lambda p: A if f(p) == 'AB' else BB if f(p) == 'BA' else A if f(p) is None else (), ctl=ctl, vmax=160, **kw)
mix('74638',1,1,b,oc,'transceptor inversor, lado A coletor aberto'); mix('74639',0,0,b,oc,'transceptor, lado A coletor aberto')
mix('74643',1,0,b,b,'transceptor: A para B inverte, B para A direto'); mix('74644',1,0,oc,oc,'transceptor misto, coletor aberto')
f620 = lambda p: ('X' if not p[19] else 'AB') if p[1] else (None if p[19] else 'BA')
for nome, inv, s, t in (('74620',1,b,'transceptor inversor, 2 enables'),('74623',0,b,'transceptor, 2 enables'),('74621',0,oc,'transceptor, 2 enables, coletor aberto'),('74622',1,oc,'transceptor inversor, 2 enables, coletor aberto')): trans(nome, 20, P245, (1,19), f620, t, inv, s)
f243 = lambda p: ('X' if p[13] else 'AB') if not p[1] else ('BA' if p[13] else None)
P243 = ((3,11),(4,10),(5,9),(6,8))
for nome, inv, s, t in (('74243',0,b,'transceptor de 4 bits'),('74242',1,b,'transceptor de 4 bits inversor'),('74759',0,oc,'transceptor de 4 bits, coletor aberto'),('74758',1,oc,'transceptor de 4 bits inversor, coletor aberto')): trans(nome, 14, P243, (1,13), f243, t, inv, s)
f863 = lambda p: (lambda ab, ba: 'X' if ab and ba else 'AB' if ab else 'BA' if ba else None)(not p[13] and not p[14], not p[1] and not p[11])
f861 = lambda p: 'X' if not p[13] and not p[1] else 'AB' if not p[13] else 'BA' if not p[1] else None
for nome, inv, t in (('74861',0,'transceptor de 10 bits'),('74862',1,'transceptor de 10 bits inversor')): trans(nome, 24, tuple((i,25-i) for i in range(2,12)), (1,13), f861, t, inv)
for nome, inv, t in (('74863',0,'transceptor de 9 bits'),('74864',1,'transceptor de 9 bits inversor')): trans(nome, 24, tuple((i,25-i) for i in range(2,11)), (1,11,13,14), f863, t, inv)
# transceptores com registro 646..654 e com latch 543/544
def treg(nome, inv, sA, sB, dois, t):
    par = tuple((3+k, 21-k) for k in range(1, 9))
    en = (lambda p: (p[3], not p[21])) if dois else (lambda p: (not p[21] and p[3], not p[21] and not p[3]))      # (A->B, B->A)
    class X(M):
        ent = tuple(range(1,12))+tuple(range(13,24)); ent = tuple(i for i in ent if i != 12); sai = tuple(i for g in par for i in g); bi = sai
        def zera(s): s.q = [None]*16
        def passo(s, p):
            ab, ba = en(p); ca, cb = s.sobe(p, 1), s.sobe(p, 23); r = {}; q = s.q; nq = list(q)
            for k, (a, c) in enumerate(par):
                va, vb = p[a], p[c]                      # valor eletrico de cada barramento
                if ca: nq[k] = s.ant[a] if s.ant[a] is not None else None
                if cb: nq[8+k] = s.ant[c] if s.ant[c] is not None else None
            s.q = nq
            for k, (a, c) in enumerate(par):
                xb = nq[k] if p[2] else p[a]; xa = nq[8+k] if p[22] else p[c]
                r[c] = (None if xb is None else sB(xb != inv)) if ab else ('Z' if not ba else None)
                r[a] = (None if xa is None else sA(xa != inv)) if ba else ('Z' if not ab else None)
            return r
    A = set(a for a, _ in par); BB = set(c for _, c in par)
    def bus(p):
        ab, ba = en(p); return set() if ab and ba else A if ab else BB if ba else A | BB
    Chip(nome, 24, X, nota=t, clk={1:'C',23:'C'}, bus=bus, ctl=(3,21), vmax=220, rnd=20)
for nome, inv, sA, sB, d, t in (('74646',0,b,b,0,'transceptor com registros'),('74648',1,b,b,0,'transceptor inversor com registros'),('74647',0,oc,oc,0,'transceptor com registros, coletor aberto'),('74649',1,oc,oc,0,'transceptor inversor com registros, coletor aberto'),
   ('74651',1,b,b,1,'transceptor inversor com registros, 2 enables'),('74652',0,b,b,1,'transceptor com registros, 2 enables'),('74653',1,oc,b,1,'transceptor inversor com registros, lado A coletor aberto'),('74654',0,oc,b,1,'transceptor com registros, lado A coletor aberto')): treg(nome, inv, sA, sB, d, t)
def tlat(nome, inv, t):
    par = tuple((3+k, 22-k) for k in range(8))
    class X(M):
        ent = (1,2,11,13,14,23)+tuple(i for g in par for i in g); sai = tuple(i for g in par for i in g); bi = sai
        def zera(s): s.q = [None]*16
        def passo(s, p):
            r = {}; ab, ba = not p[13] and not p[11], not p[2] and not p[23]
            for k, (a, c) in enumerate(par):
                if not p[14] and not p[11]: s.q[k] = p[a]
                if not p[1] and not p[23]: s.q[8+k] = p[c]
                x, y = s.q[k], s.q[8+k]
                r[c] = (None if x is None else b(x != inv)) if ab else ('Z' if not ba else None)
                r[a] = (None if y is None else b(y != inv)) if ba else ('Z' if not ab else None)
            return r
    A = set(a for a, _ in par); BB = set(c for _, c in par)
    def bus(p):
        ab, ba = not p[13] and not p[11], not p[2] and not p[23]; return set() if ab and ba else A if ab else BB if ba else A | BB
    def rot():
        o = []; aa, bb = [a for a, _ in par], [c for _, c in par]; solta = lambda l: {i: '.' for i in l}
        for D_, O_, oe, ce, le, oe2, ce2, le2 in ((aa,bb,13,11,14,2,23,1),(bb,aa,2,23,1,13,11,14)):
            o += [({**solta(aa+bb),oe2:1,ce2:1,le2:1,oe:1,ce:1,le:1},''),({oe:0,ce:0,le:0},'transparente')]
            for x in (0,255,0x55,0xAA,0x33,0xCC,0x0F,0xF0): o.append(kv(D_, x))
            o += [({le:1},'trava'),kv(D_,0x0F),kv(D_,0),({ce:1},'chip enable'),({le:0},'com /CE=1 nao carrega'),{le:1},{ce:0},({oe:1},'Z'),{oe:0},{le:0},{le:1},{oe:1},{**kv(D_,0x5A)},{le:0},{le:1},({oe:0},'mostra o guardado')]
        return o + [solta(aa+bb)]
    Chip(nome, 24, X, nota=t, bus=bus, ctl=(2,11,13,23), vmax=200, rnd=20, rot=rot)
tlat('74543', 0, 'transceptor com latches'); tlat('74544', 1, 'transceptor inversor com latches')
# 299 / 323
def m299(sinc):
    IO = (7,13,6,14,5,15,4,16)
    class X(M):
        ent = (1,2,3,9,11,12,18,19)+IO; sai = IO+(8,17); bi = IO
        def zera(s): s.q = [None]*8
        def passo(s, p):
            m = p[1]+2*p[19]
            if s.sobe(p, 12):
                if sinc and not p[9]: s.q = [0]*8
                elif m == 1: s.q = [p[11]]+s.q[:7]
                elif m == 2: s.q = s.q[1:]+[p[18]]
                elif m == 3: s.q = [s.ant[i] for i in IO]
            if not sinc and not p[9]: s.q = [0]*8
            on = not p[2] and not p[3] and m != 3
            return {**{i: b(x) if on else 'Z' for i, x in zip(IO, s.q)}, 8: b(s.q[0]), 17: b(s.q[7])}
    return X
for nome, si, t in (('74299',0,'deslocador universal de 8 bits, 3-state'),('74323',1,'deslocador universal de 8 bits, 3-state, clear sincrono')):
    X = m299(si); Chip(nome, 20, X, nota=t, clk={12:'K'}, bus=lambda p, X=X: set(X.bi) if p[2] or p[3] or (p[1] and p[19]) else set(), ctl=(1,2,3,19), vmax=140, rnd=20,
        rot=lambda: [{9:0,1:0,19:0,2:0,3:0},{12:'K'},{9:1}] + [y for pad in (0b10110010,0b01001101) for y in [({1:1,19:1},'prepara a carga'),kv((7,13,6,14,5,15,4,16),pad),{12:'K'},({i:'.' for i in X.bi},''),({1:1,19:0,11:pad&1},'desloca para a direita')] + [{12:'K'}]*3 + [({1:0,19:1,18:1-(pad&1)},'desloca para a esquerda')] + [{12:'K'}]*5 + [({2:1},'Z'),{2:0,3:1},{3:0}]])
# registradores e latches largos de 24 pinos
def larg(nome, D_, Q_, ck, t, latch=None, clr=None, pr=None, en=None, oe=(1,), invD=False):
    X0 = REG(tuple(zip(D_, Q_)), ck, latch=latch, clr=clr, pr=pr, en=en, oe=tuple((i, 0) for i in oe))
    if invD:
        class X(X0):
            def passo(s, p): q = dict(p); q.update({i: 1-p[i] for i in D_}); return X0.passo(s, q)
    else: X = X0
    Chip(nome, 24, X, nota=t, clk={} if latch else {ck: 'C'}, rnd=10)
d = lambda a, z: tuple(range(a, z)); q = lambda a, z: tuple(range(a, z, -1))
for nome, iv, x in (('74821',0,''),('74822',1,' inversor')): larg(nome, d(2,12), q(23,13), 13, 'registro de 10 bits 3-state'+x, invD=iv)
for nome, iv, x in (('74823',0,''),('74824',1,' inversor')): larg(nome, d(2,11), q(23,14), 13, 'registro de 9 bits 3-state, clear e enable'+x, clr=11, en=14, invD=iv)
for nome, iv, x in (('74825',0,''),('74826',1,' inversor')): larg(nome, d(3,11), q(22,14), 13, 'registro de 8 bits 3-state, clear, enable e 3 /OE'+x, clr=11, en=14, oe=(1,2,23), invD=iv)
for nome, iv, x in (('74841',0,''),('74842',1,' inversor')): larg(nome, d(2,12), q(23,13), 13, 'latch de 10 bits 3-state'+x, latch=1, invD=iv)
for nome, iv, x in (('74843',0,''),('74844',1,' inversor')): larg(nome, d(2,11), q(23,14), 13, 'latch de 9 bits 3-state, clear e preset'+x, latch=1, clr=11, pr=14, invD=iv)
for nome, iv, x in (('74845',0,''),('74846',1,' inversor')): larg(nome, d(3,11), q(22,14), 13, 'latch de 8 bits 3-state, clear, preset e 3 /OE'+x, latch=1, clr=11, pr=14, oe=(1,2,23), invD=iv)
def duplo(nome, t, latch, inv, limpa=0, pre=None):                 # 873/874/876/878/879/880
    G = ((1,2,23,(3,4,5,6),(22,21,20,19)),(13,11,14,(7,8,9,10),(18,17,16,15)))
    class X(M):
        ent = (1,2,23,13,11,14)+tuple(range(3,11)); sai = tuple(range(15,23))
        def zera(s): s.q = [None]*8
        def passo(s, p):
            r = {}
            for k, (cl, oe, ck, D_, Q_) in enumerate(G):
                if (p[ck] if latch else s.sobe(p, ck)): s.q[4*k:4*k+4] = [p[i] for i in D_]
                if not p[cl]: s.q[4*k:4*k+4] = [limpa]*4
                for o, x in zip(Q_, s.q[4*k:4*k+4]): r[o] = 'Z' if p[oe] else None if x is None else b(x != inv)
            return r
    Chip(nome, 24, X, nota=t, clk={} if latch else {23:'C',14:'C'}, rnd=10)
duplo('74873','2 latches de 4 bits, 3-state, clear',1,0); duplo('74874','2 registros de 4 bits, 3-state, clear',0,0); duplo('74876','2 registros de 4 bits inversores, 3-state, preset',0,1,1); duplo('74880','2 latches de 4 bits inversores, 3-state, preset',1,1,1)
# deslocadores e contadores restantes
def f395(s, p):
    if not p[1]: return [0]*4
    if s.desce(p, 10): return [p[i] for i in (3,4,5,6)] if p[7] else [p[2]]+s.q[:3]
Chip('74395', 16, ESTADO((1,2,3,4,5,6,7,9,10), (15,14,13,12,11), 4, f395, lambda q, p: {**{o: 'Z' if p[9] else b(x) for o, x in zip((15,14,13,12), q)}, 11: b(q[3])}), nota='deslocador de 4 bits, 3-state', clk={10:'C'}, rnd=16)
def f295(s, p):
    if s.desce(p, 9): return [p[i] for i in (2,3,4,5)] if p[6] else [p[1]]+s.q[:3]
Chip('74295', 14, ESTADO((1,2,3,4,5,6,8,9), (13,12,11,10), 4, f295, lambda q, p: {o: b(x) if p[8] else 'Z' for o, x in zip((13,12,11,10), q)}), nota='deslocador de 4 bits, 3-state', clk={9:'C'}, rnd=16)
def f178(s, p):
    if s.desce(p, 5): return [s.q[0]]*0 + ([p[3]]+s.q[:3]) if p[11] else [p[i] for i in (2,1,13,12)] if p[9] else s.q
Chip('74178', 14, ESTADO((1,2,3,5,9,11,12,13), (4,6,10,8), 4, f178, lambda q, p: {o: b(x) for o, x in zip((4,6,10,8), q)}), nota='deslocador de 4 bits, carga paralela', clk={5:'C'}, rnd=16)
def f867(mod_s):
    def f(s, p, n):
        m = p[1]+2*p[2]
        if s.sobe(p, 14):
            if m == 0: n = 0
            elif m == 2: n = num(p, range(3,11))
            elif not p[23] and not p[11]: n = mais(n, 256, 1 if m == 3 else -1)
        if not mod_s and m == 0: n = 0
        return n
    def out(n, p):
        m = p[1]+2*p[2]
        return {**bits(n, range(22,14,-1)), 13: 'H' if p[11] else None if n is None or m in (0,2) else b(not n == (255 if m == 3 else 0))}
    return CNT((1,2,11,14,23)+tuple(range(3,11)), tuple(range(15,23))+(13,), f, out)
def r867(): return [{14:1,23:1,11:1,1:0,2:0},{14:'K'},({2:1,**kv(range(3,11),0xF0)},'carrega'),{14:'K'},({1:1},'conta para cima'),{23:0},{11:0}] + [{14:'K'}]*18 + [({1:1,2:0},'conta para baixo')] + [{14:'K'}]*4 + [y for x in (0x0F,0x1F,0x3F,0x7F,0x80,0x55,0xAA) for y in ({2:1},{1:0,**kv(range(3,11),x)},{14:'K'},{1:1},{14:'K'},{14:'K'},{2:0},{14:'K'},{14:'K'})]
class M867(M): pass
# o modo S0/S1 passa por 00 ao trocar os dois pinos: no 867 isso limpa; so um pino muda por vez, exceto com 11 no meio
Chip('74867', 24, f867(0), nota='contador de 8 bits sobe/desce, clear assincrono', clk={14:'K'}, rot=r867); Chip('74869', 24, f867(1), nota='contador de 8 bits sobe/desce, clear sincrono', clk={14:'K'}, rot=r867)
def c69x(mod, ud, sinc):
    def f(s, p):
        n, reg = s.n, s.r
        if s.sobe(p, 9): reg = n if n is not None else None
        up = p[1] if ud else 1; clr = p[8] if ud else p[1]
        if s.sobe(p, 2):
            if sinc and not clr: n = 0
            elif not p[13]: n = num(p, (3,4,5,6))
            elif (not p[7] and not p[14]) if ud else (p[7] and p[14]): n = mais(n, mod, 1 if up else -1)
        if not sinc and not clr: n = 0
        return n, reg
    class X(M):
        ent = (1,2,3,4,5,6,7,8,9,11,12,13,14); sai = (15,16,17,18,19)
        def zera(s): s.n = s.r = None
        def passo(s, p):
            s.n, s.r = f(s, p)
            if not ud:
                if not sinc and not p[8]: s.r = 0
                if sinc and s.sobe(p, 9) and not p[8]: s.r = 0
            x = s.r if p[11] else s.n; n = s.n; tc = None if n is None or n >= mod else n == (mod-1 if (p[1] if ud else 1) else 0)
            rco = ('H' if p[14] else None if tc is None else b(not tc)) if ud else ('L' if not p[14] else b(tc))
            return {**({o: 'Z' for o in (15,16,17,18)} if p[12] else bits(x, (18,17,16,15))), 19: rco}
    return X
def r69x(mod, ud): 
    on = 0 if ud else 1
    return lambda: [{8:0,1:1 if ud else 0,2:1,13:1,7:1-on,14:1-on,11:0,12:0},{2:'K'},{8:1,1:1},{7:on,14:on}] + [{2:'K'}]*(mod+2) + [({9:'C'},'guarda no registro'),{2:'K'},({11:1},'mostra o registro'),{11:0},({12:1},'Z'),{12:0}] + ([({1:0},'desce')]+[{2:'K'}]*(mod+2) if ud else [])
for nome, mod, ud, si, t in (('74690',10,0,0,'contador decada com registro, 3-state'),('74691',16,0,0,'contador de 4 bits com registro, 3-state'),('74692',10,0,1,'contador decada com registro, clear sincrono'),('74693',16,0,1,'contador de 4 bits com registro, clear sincrono'),
   ('74696',10,1,0,'contador decada sobe/desce com registro'),('74697',16,1,0,'contador de 4 bits sobe/desce com registro'),('74698',10,1,1,'contador decada sobe/desce com registro, clear sincrono'),('74699',16,1,1,'contador de 4 bits sobe/desce com registro, clear sincrono')):
    Chip(nome, 20, c69x(mod, ud, si), nota=t, clk={2:'K',9:'C'}, rot=r69x(mod, ud))
class M398(M):
    ent = (1,4,5,6,7,11,14,15,16,17); sai = (2,3,9,8,12,13,19,18); L = ((2,3,4,5),(9,8,7,6),(12,13,14,15),(19,18,17,16))
    def zera(s): s.q = [None]*4
    def passo(s, p):
        if s.sobe(p, 11): s.q = [p[y if p[1] else x] for _, _, x, y in s.L]
        return {o: None if x is None else b(x != k) for (a, z, _, _), x in zip(s.L, s.q) for k, o in enumerate((a, z))}
Chip('74398', 20, M398, nota='4 mux 2x1 com registro, saidas complementares', clk={11:'C'})
C('74135', 16, (1,2,4,5,6,10,11,12,14,15), {3: lambda p: b(p[1]^p[2]^p[4]), 7: lambda p: b(p[5]^p[6]^p[4]), 9: lambda p: b(p[10]^p[11]^p[12]), 13: lambda p: b(p[14]^p[15]^p[12])}, '4 XOR/XNOR')
C('7487', 14, (1,2,5,8,10,13), {o: (lambda p, i=i: b(p[1] if p[8] else p[i] == p[1]) if not p[8] else b(not p[1])) for i, o in ((2,3),(5,6),(10,9),(13,12))}, 'verdadeiro/complemento/0/1 de 4 bits')
ff('74276', 20, [dict(ck=3,j=2,k=4,clr=1,pr=11,q=5),dict(ck=8,j=9,k=7,clr=1,pr=11,q=6),dict(ck=13,j=12,k=14,clr=1,pr=11,q=15),dict(ck=18,j=19,k=17,clr=1,pr=11,q=16)], '4 flip-flops J-/K, borda de descida', sobe=False, nk=True)
ff('74376', 16, [dict(ck=9,j=j,k=k,clr=1,q=o) for j, k, o in ((2,3,4),(7,6,5),(10,11,12),(15,14,13))], '4 flip-flops J-/K', nk=True)
