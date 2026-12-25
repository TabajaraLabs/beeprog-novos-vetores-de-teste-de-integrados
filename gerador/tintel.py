"""Intel 80xx/81xx/82xx - Microprocessors and Peripherals Handbook (1983) e Component Data Catalog (1981, 8243)."""
from tmpu import *
I = {**T, 'fam':'INTEL'}; IX = {**T, 'fam':'INTELX'}; IL = dict(ttl=True, cmos=False, fam='INTEL')
nb = lambda p: ()
seq = lambda a, z: tuple(range(a, z+1)) if z >= a else tuple(range(a, z-1, -1))
def bt(l, x): return {o: b(k) for o, k in zip(l, x)}      # lista de bits (com None) -> pinos
# ============================================================ logica bipolar
DI, DO = (3,5,7,9,16,18,20,22), (4,6,8,10,15,17,19,21)
class M8212(M):
    ent = DI+(1,2,11,13,14); sai = DO+(23,)
    def zera(s): s.q = [None]*8; s.sr = None
    def passo(s, p):
        ds = not p[1] and p[13]; c = ds if p[2] else p[11]
        if c: s.q = [p[i] for i in DI]
        elif not p[14]: s.q = [0]*8
        if s.desce(p, 11): s.sr = 0
        if ds or not p[14]: s.sr = 1
        r = bt(DO, s.q) if ds or p[2] else dict.fromkeys(DO, 'Z')
        r[23] = 'L' if ds else b(s.sr); return r
Chip('8212', 24, M8212, 12, 24, 'porta de 8 bits com latch e pedido de interrupcao', **IL)
P16 = ((4,3,2),(7,6,5),(9,10,11),(12,13,14))              # DI, DB, DO
def x8216(inv):
    class X(M):
        A_ = tuple(x[0] for x in P16); B_ = tuple(x[1] for x in P16); ent = A_+B_+(1,15); sai = B_+tuple(x[2] for x in P16); bi = B_
        def passo(s, p):
            r = {}
            for d, db, o in P16:
                r[db] = 'Z' if p[1] or p[15] else b(p[d] ^ inv)
                r[o] = 'Z' if p[1] or not p[15] else None if p[db] is None else b(p[db] ^ inv)
            return r
    return X
for nm, inv in (('8216',0),('8226',1)):
    m = x8216(inv); Chip(nm, 16, m, 8, 16, 'driver bidirecional de 4 bits' + (', inversor' if inv else ''), bus=lambda p, m=m: m.B_ if p[1] or p[15] else (), ctl=(1,15), **IL)
for nm, inv in (('8282',False),('8283',True)):
    Chip(nm, 20, REG([(i, 20-i) for i in range(1,9)], 11, latch=1, oe=((9,0),), inv=inv), nota='latch octal de 3 estados' + (', inversor' if inv else ''), **IL)
for nm, inv in (('8286',False),('8287',True)):
    m = BUS([(i, 20-i) for i in range(1,9)], (9,11), lambda p: None if p[9] else 'AB' if p[11] else 'BA', inv=inv)
    Chip(nm, 20, m, nota='transceptor octal' + (', inversor' if inv else ''), bus=lambda p, m=m: m.lado(p) if not p[9] else (), ctl=(9,11), **IL)
# ------------------------------------------------------------ 8228/8238
class M8228(M):
    D = (15,17,12,10,6,19,21,8); DB = (13,16,11,9,5,18,20,7); ent = D+DB+(1,2,3,4,22); sai = D+DB+(23,24,25,26,27); bi = D+DB
    def zera(s): s.q = [None]*8; s.fim = None
    def ciclo(s):
        q = s.q
        if None in q: return None
        return {0xA2:24,0x82:24,0x86:24,0x42:25,0x23:23,0x2B:23,0x00:26,0x04:26,0x10:27}.get(val(q))
    def passo(s, p):
        if not p[1]: s.q = [p[i] for i in s.D]; s.fim = 0
        if s.desce(p, 4) or s.sobe(p, 3): s.fim = 1
        c = s.ciclo(); r = dict.fromkeys(s.sai)
        if p[22]: r.update(dict.fromkeys(s.DB+(23,24,25,26,27), 'Z')); return r
        if c is None or not p[1]: return r
        le = c in (23,24,25)
        for o in (23,24,25,26,27): r[o] = 'H' if o != c or s.fim or (p[2] and le) else 'L' if (p[4] if le else not p[3]) else None
        if le and p[4] and not s.fim and not p[2]:
            for d, x in zip(s.D, s.DB): r[d] = b(p[x])
        elif not le and not p[3] and not s.fim:
            for d, x in zip(s.D, s.DB): r[x] = b(p[d])
        return r
def r8228():
    m = M8228; o = [({1:1,2:0,3:1,4:0,22:0,**solta(m.D+m.DB)},'repouso')]
    L = ((0xA2,'busca de instrucao: /MEMR'),(0x82,'leitura de memoria'),(0x86,'leitura da pilha'),(0x42,'entrada: /IOR'),(0x23,'interrupcao: /INTA'),(0x2B,'interrupcao em HALT'))
    for k, (st, t) in enumerate(L):
        o += [(kv(m.D, st), t),{1:'K'},solta(m.D),{4:1,**kv(m.DB, 0)}]+[kv(m.DB, x) for x in ((255,1<<k,0x55,0xAA) if k else (255,1,2,4,8,16,32,64,128))]
        if k == 1: o += [({2:1},'HLDA encerra a leitura')]
        o += [solta(m.DB),{4:0},{2:0}]
    for k, (st, t) in enumerate(((0x00,'escrita na memoria: /MEMW'),(0x04,'escrita na pilha'),(0x10,'saida: /IOW'))):
        o += [(kv(m.D, st), t),{1:'K'},{3:0}]+[kv(m.D, x) for x in (255,0,1,2,4,8,16,32,64,128,0x55,0xAA)]+[{3:1},solta(m.D)]
    return o+[({22:1},'/BUSEN alto: tudo em Z'),{22:0}]
for nm in ('8228','8238'): Chip(nm, 28, M8228, 14, 28, 'controlador de sistema do 8080' + (' (escrita adiantada nao testada)' if nm == '8238' else ''), clk={1:'K'}, rot=r8228, bus=nb, **I)
# ------------------------------------------------------------ 8288
class M8288(M):
    ent = (1,2,3,6,15,18,19); sai = (4,5,7,8,9,11,12,13,14,16,17)
    def zera(s): s.t = None; s.st = None; s.seg = 0
    def passo(s, p):
        st = p[19]+2*p[3]+4*p[18]; at = st != 7
        if s.sobe(p, 2):
            if s.t == 0 and at: s.t = 1; s.st = st                       # meio de T1
            elif s.t == 2: s.t = 3
            elif s.t == 4: s.t = 5
            elif s.t == 6: s.t = 7
            elif s.t is None: s.seg += 1
        elif s.desce(p, 2):
            if s.t in (1, 3): s.t += 1
            elif s.t == 5: s.t = 4 if at else 6
            elif s.t == 7: s.t = 0
            elif s.t is None and s.seg > 4 and not at: s.t = 0
        if s.t is None: return dict.fromkeys(s.sai)
        t, c = s.t, s.st; r = {}; ta = 2 <= t <= 5; io = p[1]
        cmd = {13: c == 1, 14: c == 0, 7: c in (4,5), 8: c == 6, 12: c == 2, 9: c == 6 and t >= 4, 11: c == 2 and t >= 4}
        for o, x in cmd.items(): r[o] = 'Z' if p[6] and (not io or o in (7,8,9)) else 'L' if x and ta and p[15] else 'H'
        le = c in (0,1,4,5); esc = c in (2,6); vai = t > 0
        r[5] = b(t == 0 and at and not p[2])
        r[4] = b(not (vai and le and 1 <= t <= 6))
        den = bool((le and 3 <= t <= 5) or (esc and 2 <= t <= 6)); per = c in (0,1,2) and vai
        if io: r[17] = b(not (den and per and p[15])); r[16] = None if per or (den and p[6]) else b(den and p[15])
        else:
            r[17] = b(p[15] and ((t == 0 and at and st == 0) or (t == 1 and c == 0))) if p[15] else None
            r[16] = None if den and p[6] else b(den and p[15])
        if t == 0 and at and p[2]: r = dict.fromkeys(s.sai)
        return r
def r8288():
    s3 = lambda x: {19:x & 1, 3:x >> 1 & 1, 18:x >> 2}; o = [({1:0,2:0,6:0,15:1,**s3(7)},'')]+[{2:'C'}]*7
    nomes = ('interrupcao: /INTA','leitura de I/O','escrita de I/O','HALT: so ALE','busca de instrucao','leitura de memoria','escrita de memoria')
    def cic(k, meio=()): return [(s3(k), nomes[k]),({2:1},'T1'),({2:0},'T2'),{2:1},({2:0},'T3')]+list(meio)+[s3(7),{2:1},({2:0},'T4'),{2:1},{2:0}]
    for iob in (0, 1):
        o += [({1:iob},'modo ' + ('barramento de I/O' if iob else 'sistema'))]
        for k in range(7): o += cic(k, ({15:0},{15:1}) if k != 3 else ())
        o += [({6:1},'/AEN alto: comandos em Z'),{6:0}]
    return o
Chip('8288', 20, M8288, nota='controlador de barramento do 8086/8088', clk={2:'C'}, rot=r8288, **{**I, 'vmax':1000})
# ------------------------------------------------------------ 8284A: so o que nao depende da fase do divisor
class M8284(M):
    ent = (1,3,4,6,7,11,13,14,15,17); sai = (5,10)
    def zera(s): s.c = 0; s.u = None
    def passo(s, p):
        u = (p[3],p[4],p[6],p[7],p[11],p[15],p[1],p[13])
        if u != s.u: s.u = u; s.c = 0
        elif s.desce(p, 14): s.c += 1
        if s.c < 9 or p[1] or not p[13]: return dict.fromkeys(s.sai)
        return {5: b((p[4] and not p[3]) or (p[6] and not p[7])), 10: b(not p[11])}
def r8284():
    o = [({1:1,3:1,4:0,6:0,7:1,11:0,13:1,14:0,15:1,17:0},'relogio externo em EFI, CSYNC ativo')]+[{14:'C'}]*4+[({1:0},'conta')]
    def e(d, c): return [(d, c)]+[{14:'C'}]*9
    o += e({}, 'RESET alto')+e({11:1}, 'RESET baixo')
    for a in (1, 0):
        o += [({15:a}, f'/ASYNC = {a}')]
        for d, c in (({4:1,3:0},'RDY1'),({3:1},'/AEN1 bloqueia'),({3:0},''),({4:0},''),({6:1,7:0},'RDY2'),({7:1},'/AEN2 bloqueia'),({7:0},''),({6:0},'')): o += e(d, c)
    return o+e({11:0}, 'RESET alto')
Chip('8284A', 18, M8284, nota='gerador de clock: testa RESET e READY; CLK, PCLK e o oscilador a cristal nao', clk={14:'C'}, rot=r8284, nofault=(), **I)
# ============================================================ barramento Intel: /RD /WR /CS
class I80(M):
    CS = None; tolera = False
    def cs(s, p): return not p[s.CS]
    def reg(s, p): return num(p, s.A)
    def ev(s, p):
        a = s.ant
        if s.cs(a):
            if s.sobe(p, s.WR):
                x = by(a, s.D)
                if x is None and not s.tolera: s.zera()          # gravou lixo: estado desconhecido
                else: s.escreve(s.reg(a), x)
            if s.sobe(p, s.RD): s.depois(s.reg(a))
    def dados(s, p):
        if p[s.RD] or not s.cs(p): return dict.fromkeys(s.D, 'Z')
        x = s.le(s.reg(p), p); return bt(s.D, x) if isinstance(x, list) else sai8(s.D, x)
    def depois(s, r): pass
def ci80(m):
    W = lambda r, x, c='': [({**kv(m.A, r), **kv(m.D, x), m.WR:'K'}, c)]
    R_ = lambda r, c='': [({**solta(m.D), **kv(m.A, r)}, ''), ({m.RD:0}, c), {m.RD:1}]
    def F(r): return [({**solta(m.D), **kv(m.A, r), m.CS:1}, ''), ({m.RD:0}, '/CS alto: Z'), {m.RD:1}, {m.CS:0}]
    return W, R_, F
AND1 = (0,255,1,2,4,8,16,32,64,128,0x55,0xAA)
# ------------------------------------------------------------ 8255A
class M8255(I80):
    D = seq(34,27); PA = (4,3,2,1,40,39,38,37); PB = seq(18,25); PC = (14,15,16,17,13,12,11,10); RD, WR, CS = 5, 36, 6; A = (9,8)
    ent = D+PA+PB+PC+(5,6,8,9,35,36); sai = D+PA+PB+PC; bi = sai
    # q: latches A, B, C (24); cw; f: IBF/OBF, INTR, INTE por grupo
    def zera(s): s.q = [None]*24; s.cw = None; s.f = {}
    def modo(s, x): s.cw = x; s.q = [0]*24; s.f = dict(xA=None, xB=None, iA=0, iB=0, eA=0, eB=0, lA=[None]*8, lB=[None]*8); s.f['xA'] = 0 if x & 16 else 1; s.f['xB'] = 0 if x & 2 else 1
    m1A = property(lambda s: s.cw is not None and s.cw >> 5 & 3 == 1); m1B = property(lambda s: s.cw is not None and s.cw >> 2 & 1)
    def escreve(s, r, x):
        if s.cw is None and not (r == 3 and x is not None and x & 128): return
        if r == 3:
            if x is None: s.cw = None; s.q = [None]*24
            elif x & 128:
                if x & 0x40: s.zera()
                else: s.modo(x)
            else:
                k = x >> 1 & 7; s.q[16+k] = x & 1
                if s.m1A and k == (4 if s.cw & 16 else 6): s.f['eA'] = x & 1
                if s.m1B and k == 2: s.f['eB'] = x & 1
        elif r == 2: s.q[16:24] = bitsde(x)
        else:
            s.q[8*r:8*r+8] = bitsde(x)
            if r == 0 and s.m1A and not s.cw & 16: s.f['xA'] = 0
            if r == 1 and s.m1B and not s.cw & 2: s.f['xB'] = 0
    def depois(s, r):
        if r == 0 and s.m1A and s.cw & 16: s.f['xA'] = 0
        if r == 1 and s.m1B and s.cw & 2: s.f['xB'] = 0
    def ladoC(s):                                    # funcao de cada pino da porta C
        c = s.cw; l = ['in' if c & 1 else 'out']*4 + ['in' if c & 8 else 'out']*4
        if s.m1B: l[0:3] = ['iB', 'xB', 'hB']
        if s.m1A:
            l[3] = 'iA'
            if c & 16: l[4:6] = ['hA', 'xA']
            else: l[6:8] = ['hA', 'xA']
        return l
    def le(s, r, p):
        if s.cw is None or r == 3: return None
        if r == 2:
            o = []
            for k, t in enumerate(s.ladoC()): o.append(p[s.PC[k]] if t == 'in' else s.q[16+k] if t == 'out' else s.f['e'+t[1]] if t[0] == 'h' else s.f[t])
            return o
        g = 'AB'[r]; ent = s.cw & (16 if r == 0 else 2)
        if not ent: return s.q[8*r:8*r+8]
        if (s.m1A, s.m1B)[r]: return list(s.f['l'+g])
        return [p[i] for i in (s.PA, s.PB)[r]]
    def passo(s, p):
        s.f = dict(s.f); s.ev(p)
        if p[35]: s.modo(0x9B)
        if s.cw is None: r = s.dados(p); r.update(dict.fromkeys(s.PA+s.PB+s.PC)); return r
        for g, k, P, ent, on in (('A',0,s.PA,s.cw & 16,s.m1A),('B',1,s.PB,s.cw & 2,s.m1B)):
            if not on: continue
            h = p[(s.PC[2] if g == 'B' else s.PC[4] if ent else s.PC[6])]; f = s.f
            if ent:
                if h == 0: f['x'+g] = 1; f['l'+g] = [p[i] for i in P]
                lendo = not p[s.RD] and s.cs(p) and s.reg(p) == k
                if lendo: f['i'+g] = 0; f['v'+g] = 1
                elif f['x'+g] and h == 1 and f['e'+g]: f['i'+g] = 1
                elif not f['e'+g]: f['i'+g] = 0
            else:
                if h == 0: f['x'+g] = 1
                f['i'+g] = 1 if f['x'+g] and h == 1 and f['e'+g] else 0
        r = s.dados(p)
        for k, P, ent in ((0,s.PA,s.cw & 16),(1,s.PB,s.cw & 2)): r.update(dict.fromkeys(P, 'Z') if ent else bt(P, s.q[8*k:8*k+8]))
        for k, t in enumerate(s.ladoC()): r[s.PC[k]] = 'Z' if t == 'in' or t[0] == 'h' else b(s.q[16+k]) if t == 'out' else b(s.f[t])
        return r
def r8255():
    m = M8255; W, R_, F = ci80(m); TP = m.PA+m.PB+m.PC; o = [({35:1,5:1,36:1,6:0,**solta(m.D+TP)},'reset: portas em Z'),{35:0}]
    for r, P, n in ((0,m.PA,'A'),(1,m.PB,'B'),(2,m.PC,'C')):
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(r, f'le a porta {n} = {x:02X}')
        o += [solta(P)]
    o += W(3, 0x80, 'modo 0, tudo saida')
    for r, n in ((0,'A'),(1,'B'),(2,'C')):
        for x in AND1: o += W(r, x, f'porta {n} = {x:02X}')
        o += R_(r)+W(r, 0x5A)+R_(r)
    o += W(2, 0, 'bit set/reset da porta C')
    for k in range(8): o += W(3, 2*k+1, f'liga PC{k}')
    for k in range(8): o += W(3, 2*k, f'desliga PC{k}')
    o += W(3, 0x98, 'A e C alta entram; B e C baixa saem')+[({**kv(m.PA, 0xC3), **kv(m.PC[4:], 9)}, '')]+W(1, 0x3C)+W(2, 0x06)+R_(0)+R_(1)+R_(2)+[solta(m.PA+m.PC)]
    o += W(3, 0x83, 'B e C baixa entram; A e C alta saem')+[({**kv(m.PB, 0x96), **kv(m.PC[:4], 5)}, '')]+W(0, 0x69)+W(2, 0xA0)+R_(0)+R_(1)+R_(2)+[solta(m.PB+m.PC)]
    # modo 1, entradas: STB A = PC4, STB B = PC2
    o += [({35:1},'reset'),{35:0},({13:1,16:1},'STB em repouso')]+W(3, 0xB6, 'modo 1, A e B entram')+W(3, 9, 'INTE A')+W(3, 5, 'INTE B')
    for P, st, r, x in ((m.PA,13,0,0x5C),(m.PB,16,1,0xA3),(m.PA,13,0,0xA3),(m.PB,16,1,0x5C)):
        o += [(kv(P, x), ''), ({st:0}, 'STB: guarda o dado, IBF alto'), ({st:1}, 'INTR alto'), (kv(P, x^255), 'dado ja esta no latch')]+R_(2)+R_(r, 'ler limpa INTR e IBF')
    o += [solta(TP)]
    # modo 1, saidas: ACK A = PC6, ACK B = PC2
    o += [({35:1},'reset'),{35:0},({11:1,16:1},'ACK em repouso')]+W(3, 0xA4, 'modo 1, A e B saem')+W(3, 13, 'INTE A')+W(3, 5, 'INTE B')
    for ak, r, x in ((11,0,0x5C),(16,1,0xA3),(11,0,0xA3),(16,1,0x5C)):
        o += W(r, x, 'escrever baixa /OBF e INTR')+R_(2)+[({ak:0},'ACK sobe /OBF'),({ak:1},'INTR alto')]
    return o+[solta(m.PC),({35:1},'reset'),{35:0}]+F(0)
Chip('8255A', 40, M8255, 7, 26, 'PPI: modos 0 e 1 e bit set/reset; modo 2 nao testado', clk={36:'K'}, rot=r8255, bus=nb, **I)
# ------------------------------------------------------------ 8253 / 8254
def menos(n, bcd, d=1):
    if n is None: return None
    if not bcd: return (n - d) & 0xFFFF
    x = int(f'{n:04x}'); return int(f'{(x - d) % 10000:04d}', 16)
class M8253(I80):
    D = seq(8,1); A = (19,20); RD, WR, CS = 22, 23, 21; K = (9,15,18); G = (11,14,16); O = (10,13,17); ent = D+A+K+G+(21,22,23); sai = D+O; bi = D; q54 = False
    def zera(s): s.q = [None]*48; s.c = [dict(m=None) for _ in range(3)]
    def ce(s, n, *x):
        if x: s.q[16*n:16*n+16] = [None]*16 if x[0] is None else [x[0] >> k & 1 for k in range(16)]
        else: return val(s.q[16*n:16*n+16])
    def escreve(s, r, x):
        if r == 3:
            n = x >> 6
            if n == 3:
                if not s.q54: return
                for k in range(3):
                    c = s.c[k]
                    if not x >> (k+1) & 1 or c['m'] is None: continue
                    if not x & 0x20 and c['lt'] is None: c['lt'] = s.ce(k); c['tl'] = 1
                    if not x & 0x10 and c['ls'] is None: c['ls'] = c['o'] << 7 | c['nulo'] << 6 | c['cw'] & 63
                return
            c = s.c[n]
            if x >> 4 & 3 == 0:
                if c['m'] is not None and not c['tl']: c['lt'] = s.ce(n); c['tl'] = 1
                return
            m = x >> 1 & 7; m = m - 4 if m > 5 else m
            s.c[n] = dict(m=m, bcd=x & 1, rw=x >> 4 & 3, cw=x, cr=None, lo=None, wm=0, rm=0, lt=None, tl=0, ls=None, nulo=1, pend=0, trig=0, o=int(m != 0), fogo=0); s.ce(n, None)
        else:
            c = s.c[r]
            if c['m'] is None: return
            if c['rw'] == 1: v = x
            elif c['rw'] == 2: v = x << 8
            elif not c['wm']: c['lo'] = x; c['wm'] = 1; return
            else: v = c['lo'] | x << 8; c['wm'] = 0
            c['cr'] = v; c['nulo'] = 1; c['pend'] = 1; c['fogo'] = 0
    def le(s, r, p):
        if r == 3: return None
        c = s.c[r]
        if c['m'] is None: return None
        if c['ls'] is not None: return c['ls']
        v = c['lt'] if c['tl'] else (None if c['nulo'] else s.ce(r))
        if v is None: return None
        return v >> 8 if c['rw'] == 2 or (c['rw'] == 3 and c['rm']) else v & 255
    def depois(s, r):
        if r == 3 or s.c[r]['m'] is None: return
        c = s.c[r]
        if c['ls'] is not None: c['ls'] = None; return
        if c['rw'] == 3:
            c['rm'] ^= 1
            if c['rm']: return
        c['lt'] = None; c['tl'] = 0
    def passo(s, p):
        s.c = [dict(c) for c in s.c]; s.ev(p); r = {}
        for n, c in enumerate(s.c):
            m = c['m']
            if m is None: r[s.O[n]] = None; continue
            g = p[s.G[n]]
            if s.sobe(p, s.G[n]) and m in (1,2,3,5) and c['cr'] is not None: c['trig'] = 1
            if m in (2,3) and not g: c['o'] = 1
            if s.desce(p, s.K[n]) and c['cr'] is not None:
                carga = c['trig'] or (c['pend'] and m not in (1,5))
                if carga:
                    s.ce(n, c['cr']); c['trig'] = c['pend'] = c['nulo'] = 0; c['fogo'] = 1
                    if m == 1: c['o'] = 0
                    if m in (2,3,4,5): c['o'] = 1
                elif c['nulo'] and m in (1,5): pass
                elif g or m in (1,5):
                    v = s.ce(n)
                    if m == 2:
                        if v == 1: s.ce(n, c['cr']); c['o'] = 1
                        else: v = menos(v, c['bcd']); s.ce(n, v); c['o'] = int(v != 1)
                    elif m == 3:
                        if v == 2: s.ce(n, c['cr']); c['o'] ^= 1
                        else: s.ce(n, menos(v, c['bcd'], 2))
                    else:
                        v = menos(v, c['bcd']); s.ce(n, v)
                        if m in (4,5): c['o'] = 1
                        if v == 0 and c['fogo']: c['o'] = int(m in (0,1)); c['fogo'] = 0
                elif m == 4: c['o'] = 1
            r[s.O[n]] = b(c['o'])
        return {**s.dados(p), **r}
class M8254(M8253): q54 = True
def r8253(m):
    def r():
        W, R_, F = ci80(m); K, G = m.K, m.G; o = [({**solta(m.D),21:0,22:1,23:1,**{i:0 for i in K},**{i:1 for i in G},19:0,20:0},'')]
        ck = lambda n, k=1, c='': [({K[n]:'C'}, c)]+[{K[n]:'C'}]*(k-1)
        def poe(n, md, v, bcd=0, c=''): return W(3, n << 6 | 0x30 | md << 1 | bcd, c)+W(n, v & 255)+W(n, v >> 8)
        def ve(n): return R_(n)+R_(n)
        for n in range(3):
            for v in (0x5555,0xAAAA,0x0100,0x1000,0x0000,0x8001): o += poe(n, 0, v, 0, f'contador {n}, modo 0, carga {v:04X}')+ck(n)+ve(n)+ck(n)+ve(n)
            for v in (0x1000,0x0200,0x0030): o += poe(n, 0, v, 1, f'BCD, carga {v:04X}')+ck(n)+ck(n)+ve(n)
            o += poe(n, 0, 3, 0, 'modo 0: saida sobe no zero')+ck(n, 2)+[({G[n]:0},'GATE baixo para a contagem')]+ck(n, 2)+ve(n)+[{G[n]:1}]+ck(n, 3)
            o += [({G[n]:0},'')]+poe(n, 1, 3, 0, 'modo 1: monoestavel')+ck(n)+[({G[n]:1},'gatilho')]+ck(n, 5)
            o += poe(n, 2, 4, 0, 'modo 2: divisor por 4')+ck(n, 8)+[({G[n]:0},'GATE baixo')]+ck(n)+[{G[n]:1}]+ck(n, 5)
            o += poe(n, 3, 4, 0, 'modo 3: onda quadrada')+ck(n, 9)
            o += poe(n, 4, 3, 0, 'modo 4: pulso por software')+ck(n, 6)
            o += [({G[n]:0},'')]+poe(n, 5, 3, 0, 'modo 5: pulso por gatilho')+ck(n)+[({G[n]:1},'gatilho')]+ck(n, 5)
            o += poe(n, 0, 0x1234)+ck(n)+W(3, n << 6, 'congela a contagem')+ck(n, 2)+ve(n)+ve(n)
            o += W(3, n << 6 | 0x10, 'so o byte baixo')+W(n, 0x77)+ck(n)+R_(n)
            if n < 2: o += W(3, n << 6 | 0x20, 'so o byte alto')+W(n, 0x99)+ck(n)+R_(n)
        if m.q54:
            for n in range(3): o += poe(n, (0,2,4)[n], 0x0A05+n)
            o += W(3, 0xEE, 'read-back: estado dos tres, carga pendente')
            for n in range(3): o += R_(n)
            o += ck(0)+ck(1)+ck(2)+W(3, 0xCE, 'read-back: estado e contagem')
            for n in range(3): o += R_(n)+ve(n)
        return o+F(0)
    return r
Chip('8253', 24, M8253, 12, 24, 'timer triplo: 6 modos, binario e BCD', clk={23:'K',9:'C',15:'C',18:'C'}, rot=r8253(M8253), bus=nb, **I)
Chip('8254', 24, M8254, 12, 24, 'timer triplo: 6 modos, binario, BCD e read-back', clk={23:'K',9:'C',15:'C',18:'C'}, rot=r8253(M8254), bus=nb, **I)
# ------------------------------------------------------------ 8259A
class M8259(I80):
    D = seq(11,4); A = (27,); RD, WR, CS = 3, 2, 1; IR = seq(18,25); ent = D+IR+(1,2,3,16,26,27); sai = D+(17,); bi = D
    def zera(s): s.q = [None]*8; s.pr = 0; s.w = {}; s.isr = 0; s.arm = 0; s.rr = 0; s.k = 0; s.niv = None     # q = IMR
    def escreve(s, a, x):
        if not a and x & 16: s.w = {1:x, 4:0}; s.pr = 2; s.q = [0]*8; s.isr = 0; s.arm = 0; s.rr = 0; s.k = 0
        elif s.pr == 0: return
        elif a and s.pr == 2: s.w[2] = x; s.pr = 4 if s.w[1] & 1 else 9
        elif a and s.pr == 4: s.w[4] = x; s.pr = 9
        elif s.pr != 9: return
        elif a: s.q = bitsde(x)
        elif x & 8:
            if x & 2: s.rr = x & 1
        elif x >> 5 == 1 and s.isr: s.isr &= s.isr - 1                          # EOI
        elif x >> 5 == 3: s.isr &= ~(1 << (x & 7))
    def irr(s, p):
        lv = num(p, s.IR); return lv if s.w.get(1, 0) & 8 else lv & s.arm
    def pede(s, p):
        r = s.irr(p) & ~val(s.q)
        for k in range(8):
            if s.isr >> k & 1: return None
            if r >> k & 1: return k
    def le(s, a, p):
        if s.pr != 9: return None
        return val(s.q) if a else (s.isr if s.rr else s.irr(p))
    def passo(s, p):
        s.w = dict(s.w); s.ev(p)
        for k, i in enumerate(s.IR):
            if s.sobe(p, i): s.arm |= 1 << k
            elif not p[i]: s.arm &= ~(1 << k)
        r = s.dados(p); fim = 0
        if s.pr == 9:
            u86 = s.w[4] & 1
            if s.desce(p, 26):
                s.k += 1
                if s.k == 1:
                    n = s.pede(p); s.niv = 7 if n is None else n
                    if n is not None: s.isr |= 1 << n; s.arm &= ~(1 << n)
            if s.sobe(p, 26) and s.k == (2 if u86 else 3):
                s.k = 0
                if s.w[4] & 2: s.isr &= ~(1 << s.niv)
            if not p[26] and s.k == 0: r.update(dict.fromkeys(s.D))
            elif not p[26]:
                n = s.niv
                if u86: x = None if s.k == 1 else (s.w[2] & 0xF8) | n
                else: x = 0xCD if s.k == 1 else ((s.w[1] & 0xE0) | n << 2 if s.w[1] & 4 else (s.w[1] & 0xC0) | n << 3) if s.k == 2 else s.w[2]
                r.update(dict.fromkeys(s.D, 'Z') if u86 and s.k == 1 else sai8(s.D, x))
            r[17] = None if s.k or not p[26] else b(s.pede(p) is not None)
        else: r[17] = None
        return r
def r8259():
    m = M8259; W, R_, F = ci80(m); o = [({**solta(m.D),1:0,2:1,3:1,16:1,26:1,27:0,**kv(m.IR, 0)},'')]
    IA = lambda k: sum(([({26:0}, 'INTA' if j == 0 else ''), {26:1}] for j in range(k)), [])
    def ini(i1, i2, i4, c): return W(0, i1, c)+W(1, i2)+(W(1, i4) if i1 & 1 else [])
    o += ini(0x17, 0x20, 1, 'modo 8086, borda, vetor 20h')+R_(1, 'IMR zerado')
    for x in AND1: o += W(1, x, f'IMR = {x:02X}')+R_(1)
    o += W(1, 0)
    for k in range(8): o += [solta(m.D),({m.IR[k]:1}, f'IR{k}')]+R_(0, 'IRR')+IA(2)+W(0, 0x0B, 'escolhe o ISR')+R_(0)+W(0, 0x20, 'EOI')+R_(0)+W(0, 0x0A)+[{m.IR[k]:0}]
    for k in range(8): o += W(1, 1 << k, f'mascara IR{k}')+[({m.IR[k]:1}, 'mascarado: INT fica baixo'), {m.IR[k]:0}]
    o += W(1, 0)+[solta(m.D),({m.IR[5]:1}, 'prioridade: IR5'),{m.IR[7]:1},{m.IR[2]:1}]+R_(0)+IA(2)+[({m.IR[3]:1}, 'IR3 espera'),({m.IR[0]:1}, 'IR0 passa na frente')]+IA(2)+W(0, 0x0B)+R_(0)+W(0, 0x20)+W(0, 0x20)+[solta(m.D)]+IA(2)+W(0, 0x63, 'EOI especifico')+R_(0)+[kv(m.IR, 0)]
    for v in (0xF8, 0xA8, 0x50): o += ini(0x17, v, 3, f'fim automatico, vetor {v:02X}')+[solta(m.D),{m.IR[1]:1}]+IA(2)+[{m.IR[1]:0}]
    o += ini(0x1F, 0x40, 3, 'por nivel')+[solta(m.D),{m.IR[4]:1}]+IA(2)+IA(2)+[{m.IR[4]:0}]
    for i1, hi in ((0xB6,0x5A),(0x52,0xA5),(0xF2,0x00),(0x16,0xFF)):
        o += ini(i1, hi, 0, 'modo 8080/85: CALL')
        for k in (0,3,7,5): o += [solta(m.D),({m.IR[k]:1}, '')]+IA(3)+[{m.IR[k]:0}]+W(0, 0x20)
    return o+F(1)
Chip('8259A', 28, M8259, 14, 28, 'controlador de interrupcoes: modos 8080 e 8086, sem cascata nem rotacao', clk={2:'K'}, rot=r8259, bus=nb, **I)
# ------------------------------------------------------------ 8243
class M8243(M):
    P2 = (11,10,9,8); P = ((2,3,4,5),(1,23,22,21),(20,19,18,17),(13,14,15,16)); TP = sum(P, ()); ent = P2+TP+(6,7); sai = P2+TP; bi = sai
    def zera(s): s.q = [None]*16; s.on = [None]*4; s.op = None
    def passo(s, p):
        a = s.ant
        if s.desce(p, 7) and not p[6]:
            x = by(a, s.P2); s.op = None if x is None else (x >> 2, x & 3)
            if s.op and s.op[0] == 0: s.on[s.op[1]] = 0
        r = dict.fromkeys(s.P2, 'Z')
        if s.op:
            c, n = s.op
            if c == 0 and not p[7]: r = {o: b(p[i]) for o, i in zip(s.P2, s.P[n])}
            if s.sobe(p, 7):
                if c:
                    for k in range(4):
                        d, v = a[s.P2[k]], s.q[4*n+k]
                        s.q[4*n+k] = d if c == 1 else (1 if d or v else 0 if (d, v) == (0, 0) else None) if c == 2 else (0 if d == 0 or v == 0 else 1 if (d, v) == (1, 1) else None)
                    s.on[n] = 1
                s.op = None; r = dict.fromkeys(s.P2, 'Z')
        for n, P in enumerate(s.P): r.update(dict.fromkeys(P) if s.on[n] is None else dict.fromkeys(P, 'Z') if not s.on[n] else bt(P, s.q[4*n:4*n+4]))
        return r
def r8243():
    m = M8243
    def cmd(c, n, x, t=''): return [(kv(m.P2, c << 2 | n), ''),{7:0},kv(m.P2, x),({7:1}, t),solta(m.P2)]
    def lp(n):                                       # deixa na porta o mesmo valor do comando: o CI nunca briga com o testador
        P = m.P[n]; c = [(kv(m.P2, n), ''),{7:0},solta(m.P2)]
        return cmd(1, n, n)+c+[({7:1}, f'porta {n+4} vira entrada'),(kv(P, n), '')]+c+[(kv(P, x), f'le a porta {n+4} = {x:X}') for x in (0,15,1,2,4,8,5,10)]+[{7:1},solta(P)]
    o = [({6:0,7:1,**solta(m.P2+m.TP)}, '')]
    for n in range(4):
        for x in (0,15,1,2,4,8,5,10): o += cmd(1, n, x, f'porta {n+4} = {x:X}')
        o += cmd(2, n, 5, 'OU')+cmd(3, n, 9, 'E')+cmd(3, n, 0)+cmd(2, n, 6)
    for n in range(4): o += cmd(1, n, (9,6,3,12)[n])
    o += [({6:1}, '/CS alto ignora o comando')]+cmd(1, 0, 0)+[{6:0}]
    for n in range(4): o += lp(n)
    return o
Chip('8243', 24, M8243, 12, 24, 'expansor de E/S do 8048: escrita, OU, E e leitura nas 4 portas', rot=r8243, bus=nb, **I)
# ------------------------------------------------------------ MCS-85: barramento multiplexado
def mux85(m):
    AL = lambda a: [({**kv(m.D, a & 255), **kv(m.AH, a >> 8), m.ALE:'C'}, '')]
    W = lambda a, x, c='': [({**kv(m.D, a & 255), **kv(m.AH, a >> 8), m.ALE:'C'}, c), ({**kv(m.D, x), m.WR:'K'}, '')]
    R_ = lambda a, c='': [({**kv(m.D, a & 255), **kv(m.AH, a >> 8), m.ALE:'C'}, ''), ({**solta(m.D), m.RD:0}, c), {m.RD:1}]
    return W, R_
class M85(M):
    """trava em ALE: endereco, habilitacoes e IO/M; esc(a,x) na subida de /WR, le(a,p) com /RD baixo."""
    AH = ()
    def ev(s, p):
        a = s.ant
        if s.desce(p, s.ALE): x = by(a, s.D); s.a = None if x is None else (x | num(a, s.AH) << 8, bool(s.hab(a)), s.iom(a))
        if s.sobe(p, s.WR) and s.a and s.a[1] and s.sel(a): s.esc(s.a[0], s.a[2], by(a, s.D))
    def iom(s, p): return 0
    def sel(s, p): return True
    def lendo(s, p): return not p[s.RD]
    def dados(s, p):
        if p[s.ALE]: return dict.fromkeys(s.D, 'Z' if not s.lendo(p) else None)
        if not s.lendo(p): return dict.fromkeys(s.D, 'Z')
        if s.a is None: return dict.fromkeys(s.D)
        if not (s.a[1] and s.sel(p)): return dict.fromkeys(s.D, 'Z')
        x = s.le(s.a[0], s.a[2], p); return bt(s.D, x) if isinstance(x, list) else sai8(s.D, x)
A85 = sorted({0,1,2,4,8,16,32,64,128,256,512,1023,511,767,895,959,991,1007,1015,1019,1021,1022} | set(random.Random(8185).sample(range(1024), 75)))
class M8185(M85):
    D = seq(1,8); AH = (10,11); ALE, RD, WR = 15, 17, 16; ent = D+AH+(12,13,14,15,16,17); sai = D; bi = D; fbits = [8*a+k for a in A85 for k in range(8)]
    def zera(s): s.q = [None]*8192; s.a = None
    def hab(s, p): return not p[13] and p[12]
    def sel(s, p): return not p[14]
    def esc(s, a, i, x): s.q[8*a:8*a+8] = bitsde(x)
    def le(s, a, i, p): return s.q[8*a:8*a+8]
    def passo(s, p): s.ev(p); return s.dados(p)
PAE = lambda a: (a * 37 + (a >> 8) * 91 + 0x5B) & 255
def r8185():
    m = M8185; W, R_ = mux85(m); o = [({**solta(m.D),10:0,11:0,12:1,13:0,14:0,15:0,16:1,17:1},'')]
    for inv in (0, 255):
        for a in A85: o += W(a, PAE(a) ^ inv, ('complemento' if inv else 'grava') if a == 0 else '')
        for a in A85: o += R_(a, 'le' if a == 0 else '')
    for k, x in ((13,1),(12,0),(14,1)): o += [({k:x}, f'pino {k} desativa')]+W(0, PAE(0) ^ 255)+R_(0, 'Z')+[({k:1-x}, '')]+R_(0, 'nao gravou')
    return o
Chip('8185', 18, M8185, 9, 18, f'RAM 1Kx8 multiplexada: amostra de {len(A85)} enderecos', clk={15:'C',16:'K'}, rot=r8185, bus=nb, **I)
class M8155(M85):
    D = seq(12,19); PA = seq(21,28); PB = seq(29,36); PC = (37,38,39,1,2,5); ALE, RD, WR = 11, 9, 10; CEA = 0
    ent = D+PA+PB+PC+(3,4,7,8,9,10,11); sai = D+PA+PB+PC; bi = sai; fbits = range(256*8)
    def zera(s): s.q = [None]*2048; s.a = None; s.cw = None; s.o = [None]*22
    def hab(s, p): return p[8] == s.CEA
    def iom(s, p): return p[7]
    def saem(s): return None if s.cw is None or s.cw & 12 not in (0, 12) else (s.cw & 1, s.cw >> 1 & 1, int(s.cw & 12 == 12))
    def esc(s, a, i, x):
        if not i: s.q[8*a:8*a+8] = bitsde(x); return
        a &= 7
        if a == 0:
            s.cw = x; k = s.saem()
            for n, (z, u) in enumerate(((0,8),(8,16),(16,22))):
                if k is None or not k[n]: s.o[z:u] = [None if k is None else 0]*(u-z)
        elif a < 4:
            k = s.saem(); z, u = ((0,8),(8,16),(16,22))[a-1]
            if k is None: s.o[z:u] = [None]*(u-z)
            elif k[a-1]: s.o[z:u] = bitsde(x)[:u-z]
    def le(s, a, i, p):
        if not i: return s.q[8*a:8*a+8]
        a &= 7; k = s.saem()
        if a == 0 or a > 3 or k is None: return None
        z, u = ((0,8),(8,16),(16,22))[a-1]; P = (s.PA,s.PB,s.PC)[a-1]
        return ((s.o[z:u] if k[a-1] else [p[i] for i in P]) + [None]*2)[:8]
    def passo(s, p):
        s.ev(p)
        if p[4]: s.cw = 0; s.o = [0]*22
        r = s.dados(p); k = s.saem()
        for n, (P, z) in enumerate(((s.PA,0),(s.PB,8),(s.PC,16))): r.update(dict.fromkeys(P) if k is None else bt(P, s.o[z:z+len(P)]) if k[n] else dict.fromkeys(P, 'Z'))
        return r
class M8156(M8155): CEA = 1
def ini85(m): return [({**solta(m.D+m.PA+m.PB+m.PC),3:0,4:1,7:0,8:m.CEA,9:1,10:1,11:0},'reset: portas em Z'),{4:0}]
def r8155ram(m, parte):
    def r():
        W, R_ = mux85(m); o = ini85(m); A = range(86*parte, min(256, 86*parte+86))
        for inv in (0, 255):
            for a in A: o += W(a, PAD(a) ^ inv, ('complemento' if inv else 'grava a RAM') if a == A[0] else '')
            for a in A: o += R_(a, 'le a RAM' if a == A[0] else '')
        return o
    return r
AP = [0]+[1 << k for k in range(8)]+[255 ^ (1 << k) for k in range(8)]+[255]
def r8155io(m):
    def r():
        W, R_ = mux85(m); o = ini85(m)
        for inv in (0, 255):
            for a in AP: o += W(a, PAD(a) ^ inv, 'linhas de endereco' if a == 0 else '')
            for a in AP: o += R_(a)
        o += [({7:1}, 'registros de E/S')]
        for r_, P, n in ((1,m.PA,'A'),(2,m.PB,'B'),(3,m.PC,'C')):
            for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(r_, f'le a porta {n} = {x:02X}')
            o += [solta(P)]
        o += W(0, 0x0F, 'tudo saida, comeca em 0')
        for r_, n in ((1,'A'),(2,'B'),(3,'C')):
            for x in AND1[:-4] + (0x55,0xAA) if n == 'C' else AND1: o += W(r_, x, f'porta {n} = {x:02X}')
            o += R_(r_)+W(r_, 0x5A)+R_(r_)
        o += W(0, 0x01, 'so a porta A sai')+R_(1)+W(0, 0x0E, 'B e C saem, latch zerado')+W(1, 255, 'porta A em entrada ignora')+[(kv(m.PA, 0x96), '')]+R_(1)+[solta(m.PA)]
        o += W(0, 0x0F)+[({8:1-m.CEA}, 'CE inativo')]+W(1, 255)+R_(1, 'Z')+[{8:m.CEA}]+R_(1)
        return o+[({7:0}, 'a RAM continua la')]+R_(0)+R_(255)+[({4:1}, 'reset'),{4:0}]
    return r
for nm, m in (('8155',M8155),('8156',M8156)):
    Chip(nm+'_PORTAS', 40, type('X', (m,), {'fbits': [8*a+k for a in AP for k in range(8)]}), 20, 40, 'portas A, B e C e linhas de endereco da RAM; timer nao testado', clk={11:'C',10:'K'}, rot=r8155io(m), bus=nb, **I)
    for k in range(3):
        mk = type('X', (m,), {'fbits': range(86*8*k, min(2048, 86*8*(k+1)))}); Chip(f'{nm}_RAM{k+1}', 40, mk, 20, 40, f'RAM 256x8, parte {k+1} de 3', clk={11:'C',10:'K'}, rot=r8155ram(m, k), bus=nb, **I)
class M8355(M85):
    D = seq(12,19); AH = (21,22,23); PA = seq(24,31); PB = seq(32,39); ALE, RD, WR = 11, 9, 10; ent = D+AH+PA+PB+(1,2,3,4,7,8,9,10,11); sai = D+PA+PB+(6,); bi = D+PA+PB
    def zera(s): s.q = [None]*32; s.a = None; s.rd = None        # latch A, latch B, DDR A, DDR B
    def hab(s, p): return not p[1] and p[2]
    def iom(s, p): return p[7]
    def lendo(s, p): return not p[9] or not p[8]
    def esc(s, a, i, x): k = 8*(a & 3); s.q[k:k+8] = bitsde(x)
    def le(s, a, i, p):
        if not (i or not p[8]) or a & 2: return None
        k = 8*(a & 1); P = (s.PA, s.PB)[a & 1]
        return [None if s.q[16+k+j] is None else s.q[k+j] if s.q[16+k+j] else p[P[j]] for j in range(8)]
    def passo(s, p):
        s.ev(p)
        if p[4]: s.q[16:32] = [0]*16
        if p[11]: s.rd = 0 if s.hab(p) else 1
        elif s.sobe(p, 3) and s.rd == 0: s.rd = 1
        r = s.dados(p)
        for n, P in enumerate((s.PA, s.PB)):
            for j, i in enumerate(P): d = s.q[16+8*n+j]; r[i] = None if d is None else b(s.q[8*n+j]) if d else 'Z'
        r[6] = None if s.rd is None else 'Z' if s.rd else 'L'; return r
def r8355():
    m = M8355; W, R_ = mux85(m); o = [({**solta(m.D+m.PA+m.PB),1:0,2:1,3:0,4:1,7:1,8:1,9:1,10:1,11:0,21:0,22:0,23:0},'reset: portas em Z'),{4:0}]
    for k, P, n in ((0,m.PA,'A'),(1,m.PB,'B')):
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(k, f'le a porta {n} = {x:02X}')
        o += [solta(P)]+W(k, 0)+W(2+k, 255, f'porta {n} toda saida')
        for x in AND1: o += W(k, x, f'porta {n} = {x:02X}')
        o += R_(k)+W(k, 0x5A)+R_(k)+W(k, 0xFF)
        for x in (1,2,4,8,16,32,64,128,0x0F): o += W(2+k, x, f'direcao = {x:02X}')
        o += [(kv(P[4:], 0xA), '')]+R_(k, 'metade entrada, metade saida')+[solta(P)]+W(2+k, 0)
    o += [({7:0}, 'leitura por /IOR'), (kv(m.PA, 0xC5), ''), (kv(m.D, 0), ''), {11:'C'}, ({**solta(m.D), 8:0}, ''), {8:1}, solta(m.PA), {7:1}]
    for k, x in ((1,1),(2,0)): o += [({k:x}, f'pino {k} desativa')]+R_(0, 'Z')+[{k:1-x}]
    return o+[(kv(m.D, 0), ''), ({11:1}, 'READY baixo com ALE'), {11:0}, ({3:'C'}, 'CLK solta READY'), ({4:1}, 'reset'), {4:0}]
Chip('8355_PORTAS', 40, M8355, 20, (5,40), 'portas, direcao e READY; a ROM se le como memoria', clk={11:'C',10:'K',3:'C'}, rot=r8355, bus=nb, **I)
Chip('8755A_PORTAS', 40, M8355, 20, (5,40), 'portas, direcao e READY; a EPROM se le no proprio programador', clk={11:'C',10:'K',3:'C'}, rot=r8355, bus=nb, **I)
# ------------------------------------------------------------ 8237A e 8257: registros
class M8237(I80):
    tolera = True; D = (30,29,28,27,26,23,22,21); A = (32,33,34,35); RD, WR, CS = 1, 2, 11; ent = D+A+(1,2,6,7,11,12,13,16,17,18,19); sai = D+(8,9,10,14,15,24,25); bi = D; DRQ = (19,18,17,16)
    def zera(s): s.q = [None]*128; s.ff = None; s.mk = None; s.n = 0; s.u = None
    def limpa(s): s.ff = 0; s.mk = 15; s.u = None
    def escreve(s, r, x):
        if r < 8:
            if s.ff is not None: k = 16*r+8*s.ff; s.q[k:k+8] = bitsde(x); s.ff ^= 1
        elif r == 12: s.ff = 0
        elif r == 13: s.limpa()
        elif s.mk is None: pass
        elif r == 10: s.mk = s.mk | 1 << (x & 3) if x & 4 else s.mk & ~(1 << (x & 3))
        elif r == 14: s.mk = 0
        elif r == 15: s.mk = x & 15
    def le(s, r, p): return None if r > 7 or s.ff is None else s.q[16*r+8*s.ff:16*r+8*s.ff+8]
    def depois(s, r):
        if r < 8 and s.ff is not None: s.ff ^= 1
    def passo(s, p):
        s.ev(p)
        if p[13]: s.limpa()
        r = s.dados(p); ok = s.ff is not None; v = None
        if ok:
            v = int(any(p[i] and not s.mk >> k & 1 for k, i in enumerate(s.DRQ)))
            if v != s.u and not (s.u == 1): s.u = v; s.n = 0
            elif v != s.u: v = None                    # pedido retirado antes de HLDA: nao afirma nada ate o master clear
            elif s.desce(p, 12): s.n += 1
        r[10] = None if v is None or s.n < 4 else b(v); r[9] = 'L' if ok else None; r[8] = 'L' if ok else None
        r.update(dict.fromkeys((14,15,24,25), 'H' if ok else None)); return r
def r8237():
    m = M8237; W, R_, F = ci80(m); ck = [{12:'C'}]*5; o = [({**solta(m.D),1:1,2:1,6:1,7:0,11:0,12:0,13:1,**kv(m.DRQ, 0)},'reset')]+ck+[{13:0}]+ck
    for f in (lambda r: 0x35A7*(r+1) & 0xFFFF, lambda r: (0x35A7*(r+1) & 0xFFFF) ^ 0xFFFF):
        for r in range(8): o += W(r, f(r) & 255, f'canal {r >> 1}: ' + ('contagem' if r & 1 else 'endereco'))+W(r, f(r) >> 8)
        for r in range(8): o += R_(r)+R_(r)
    o += W(0, 0x77)+W(12, 0, 'zera o byte pointer')+R_(0)+R_(0)
    for k in range(4):
        o += W(13, 0, 'master clear')+ck+W(8, 0)+[({m.DRQ[k]:1}, f'DREQ{k} mascarado')]+ck+W(10, k, f'libera o canal {k}')+ck+W(13, 0)+[{m.DRQ[k]:0}]+ck
    return o+F(0)
Chip('8237A', 40, M8237, 20, (31,5), 'DMA: registros, mascara e HRQ; a transferencia nao e testada', clk={2:'K',12:'C'}, rot=r8237, bus=nb, **I)
class M8257(I80):
    tolera = True; D = (30,29,28,27,26,23,22,21); A = (32,33,34,35); RD, WR, CS = 1, 2, 11; ent = D+A+(1,2,6,7,11,12,13,16,17,18,19); sai = D+(9,10,14,15,24,25); bi = D
    def zera(s): s.q = [None]*128; s.ff = None
    def escreve(s, r, x):
        if r == 8: s.ff = 0
        elif r < 8 and s.ff is not None: k = 16*r+8*s.ff; s.q[k:k+8] = bitsde(x); s.ff ^= 1
    def le(s, r, p): return None if s.ff is None else 0 if r == 8 else s.q[16*r+8*s.ff:16*r+8*s.ff+8] if r < 8 else None
    def depois(s, r):
        if r < 8 and s.ff is not None: s.ff ^= 1
    def passo(s, p):
        s.ev(p)
        if p[13]: s.ff = 0
        r = s.dados(p); ok = s.ff is not None; r.update({9: 'L' if ok else None, 10: 'L' if ok else None}); r.update(dict.fromkeys((14,15,24,25), 'H' if ok else None)); return r
def r8257():
    m = M8257; W, R_, F = ci80(m); ck = [{12:'C'}]*4; o = [({**solta(m.D),1:1,2:1,6:1,7:0,11:0,12:0,13:1,16:0,17:0,18:0,19:0},'reset')]+ck+[{13:0}]+ck+W(8, 0, 'canais desligados')+R_(8, 'status = 00')
    for f in (lambda r: 0x35A7*(r+1) & 0xFFFF, lambda r: (0x35A7*(r+1) & 0xFFFF) ^ 0xFFFF):
        for r in range(8): o += W(r, f(r) & 255, f'canal {r >> 1}: ' + ('contagem' if r & 1 else 'endereco'))+W(r, f(r) >> 8)
        for r in range(8): o += R_(r)+R_(r)
    return o+F(0)
Chip('8257_X', 40, M8257, 20, 31, 'EXPERIMENTAL (clock maximo de 4 us). DMA: registros; a transferencia nao e testada', clk={2:'K',12:'C'}, rot=r8257, bus=nb, **IX)
# ------------------------------------------------------------ 8251A e 8279
class M8251(I80):
    D = (27,28,1,2,5,6,7,8); A = (12,); RD, WR, CS = 13, 10, 11; ent = D+(3,9,10,11,12,13,17,20,21,22,25); sai = D+(15,18,19,23,24); bi = D
    def zera(s): s.e = None; s.cmd = None; s.n = 0; s.u = None
    def escreve(s, r, x):
        if not r or s.e is None: return
        if s.e == 0: s.e = 1; s.cmd = 0
        elif x & 0x40: s.e = 0; s.cmd = 0
        else: s.cmd = x
        s.n = 0
    def le(s, r, p): return None if not r or s.e != 1 or s.n < 30 else 5 | (0 if p[22] else 128)
    def passo(s, p):
        if s.u != (p[17], p[22]): s.u = (p[17], p[22]); s.n = 0
        s.ev(p)
        if p[21]: s.e = 0; s.cmd = 0; s.n = 0; s.u = (p[17], p[22])
        elif s.desce(p, 20): s.n += 1
        r = s.dados(p); ok = s.e == 1 and s.n >= 30
        r.update({24: b(not s.cmd >> 1 & 1) if ok else None, 23: b(not s.cmd >> 5 & 1) if ok else None, 15: b(s.cmd & 1 and not p[17]) if ok else None, 18: 'H' if ok else None, 19: b(not s.cmd >> 3 & 1) if ok else None}); return r
def r8251():
    m = M8251; W, R_, F = ci80(m); ck = [{20:'C'}]*30; o = [({**solta(m.D),3:1,9:0,10:1,11:0,12:1,13:1,17:0,20:0,21:1,22:0,25:0},'reset')]+ck[:10]+[{21:0}]+ck[:10]+W(1, 0x4D, 'modo: assincrono, 8 bits, 1x')
    for x, t in ((0x00,'tudo desligado'),(0x02,'/DTR baixo'),(0x20,'/RTS baixo'),(0x01,'transmissor ligado'),(0x09,'break'),(0x23,'')): o += W(1, x, t)+[solta(m.D)]+ck+R_(1, 'status')
    o += [({22:1}, '/DSR alto')]+ck+R_(1)+[({17:1}, '/CTS alto baixa TxRDY')]+ck+R_(1)+W(1, 0x40, 'reset interno')+ck[:10]+W(1, 0x4D)+W(1, 0x22)+[solta(m.D)]+ck+R_(1)
    return o+F(1)
Chip('8251A_X', 28, M8251, 4, 26, 'EXPERIMENTAL (clock maximo de 1,35 us). USART: comandos, status e modem; nao testa a serial', clk={10:'K',20:'C'}, rot=r8251, bus=nb, **IX)
class M8279(I80):
    D = seq(12,19); A = (21,); RD, WR, CS = 10, 11, 22; RL = (38,39,1,2,5,6,7,8); ent = D+RL+(3,9,10,11,21,22,36,37); sai = D+(4,); bi = D
    def zera(s): s.q = [None]*128; s.md = None; s.p = None; s.ai = 0; s.src = None; s.fifo = None
    def escreve(s, r, x):
        if s.md is None: return
        if r:
            c = x >> 5
            if c == 0: s.md = x & 7; s.fifo = None
            elif c == 2: s.src = 'F'
            elif c in (3, 4): s.p = x & 15; s.ai = x >> 4 & 1; s.src = 'D' if c == 3 else s.src
            elif c == 6 and x & 2: s.fifo = []
        elif s.p is not None:
            s.q[8*s.p:8*s.p+8] = bitsde(x); s.p = (s.p + s.ai) & 15
    def le(s, r, p):
        if s.md is None: return None
        if r: return None if s.fifo is None else [len(s.fifo) >> k & 1 for k in range(3)] + [0]*3 + [None]*2
        if s.src == 'D' and s.p is not None: return s.q[8*s.p:8*s.p+8]
        return s.fifo[0] if s.src == 'F' and s.fifo else None
    def depois(s, r):
        if r or s.md is None: return
        if s.src == 'D' and s.p is not None: s.p = (s.p + s.ai) & 15
        elif s.src == 'F' and s.fifo: s.fifo = s.fifo[1:]
    def passo(s, p):
        s.ev(p)
        if p[9]: s.md = 0; s.fifo = None; s.src = None
        elif s.sobe(p, 37) and s.md in (6, 7) and s.fifo is not None: s.fifo = s.fifo + [by(p, s.RL)]
        r = s.dados(p); r[4] = None if s.fifo is None else b(len(s.fifo) > 0); return r
def r8279():
    m = M8279; W, R_, F = ci80(m); ck = [{3:'C'}]*4; o = [({**solta(m.D),**kv(m.RL, 255),3:0,9:1,10:1,11:1,21:0,22:0,36:1,37:0},'reset')]+ck*3+[{9:0}]+ck+W(1, 0x22, 'prescaler = 2')+ck+W(1, 0x0E, 'entrada por strobe')+ck
    for inv in (0, 255):
        o += W(1, 0x90, 'grava a RAM do display')+ck
        for a in range(16): o += W(0, (a*37+0x5B & 255) ^ inv)+[solta(m.D)]+ck
        o += W(1, 0x70, 'le a RAM do display')+[solta(m.D)]+ck
        for a in range(16): o += R_(0)+ck[:2]
    o += W(1, 0xC2, 'limpa a FIFO')+[solta(m.D)]+ck*2+R_(1, 'status = vazia')
    for l in ((0,255,0x55,0xAA,1,2,4),(8,16,32,64,128,0x0F,0xF0)):
        for k, x in enumerate(l): o += [(kv(m.RL, x), ''), ({37:1}, 'strobe guarda RL na FIFO'), {37:0}]+ck+R_(1, f'{k+1} na FIFO')
        o += W(1, 0x40, 'le a FIFO')+[solta(m.D)]+ck
        for x in l: o += R_(0)+ck
        o += R_(1)
    return o+F(1)
Chip('8279_X', 40, M8279, 20, 40, 'EXPERIMENTAL (depende do clock interno). RAM do display e FIFO; nao testa a varredura', clk={11:'K',3:'C'}, rot=r8279, bus=nb, **IX)
