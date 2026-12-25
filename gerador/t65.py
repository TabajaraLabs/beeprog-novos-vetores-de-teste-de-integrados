"""Familia 65xx - MOS Technology Data Catalog (1982) e Rockwell Data Book (1985). Mais o teste de displays de 7 segmentos."""
from tintel import *
F6 = {**T, 'fam':'65'}; F6X = {**T, 'fam':'65X'}
A7_ = seq(2,9); B7_ = seq(10,17)
m = BUS([(i, 20-i) for i in range(2,10)], (1,19), lambda p: None if p[19] else 'AB' if p[1] else 'BA')
Chip('65245', 20, m, nota='transceptor octal NMOS, mesma pinagem do 74245', bus=lambda p, m=m: m.lado(p) if not p[19] else (), ctl=(1,19), ttl=True, cmos=False, fam='65')
# ------------------------------------------------------------ 6523 / 6525: tres portas, sem clock (/CS e o strobe)
class M6525(M):
    D = seq(33,40); PO = (A7_, B7_, seq(25,32)); TP = sum(PO, ()); RW, CS, RES = 19, 18, 21; A = (24,23,22); ent = D+TP+A+(18,19,21); sai = D+TP; bi = sai
    def zera(s): s.q = [None]*48                      # PRA PRB PRC DDRA DDRB DDRC
    def passo(s, p):
        a = s.ant
        if s.sobe(p, s.CS) and not a[s.RW]:
            r = num(a, s.A); x = by(a, s.D)
            if r < 6: s.q[8*r:8*r+8] = bitsde(x)
        if not p[s.RES]: s.q = [0]*48
        r = dict.fromkeys(s.D, 'Z')
        if not p[s.CS] and p[s.RW]:
            n = num(p, s.A); r = dict.fromkeys(s.D)
            if n < 3: r = bt(s.D, [None if s.q[24+8*n+k] is None else s.q[8*n+k] if s.q[24+8*n+k] else p[i] for k, i in enumerate(s.PO[n])])
            elif n < 6: r = bt(s.D, s.q[8*n:8*n+8])
        for n, P in enumerate(s.PO):
            for k, i in enumerate(P): d = s.q[24+8*n+k]; r[i] = None if d is None else b(s.q[8*n+k]) if d else 'Z'
        return r
def r6525():
    m = M6525; W = lambda r, x, c='': [({**kv(m.A, r), **kv(m.D, x), m.RW:0}, ''), ({m.CS:'K'}, c)]
    R_ = lambda r, c='': [({**solta(m.D), **kv(m.A, r), m.RW:1}, ''), ({m.CS:0}, c), {m.CS:1}]
    o = [({18:1,19:1,21:0,24:0,23:0,22:0,**solta(m.D+m.TP)}, 'reset: portas em Z'),{21:1}]
    for n, P in enumerate(m.PO):
        nm = 'ABC'[n]; o += R_(3+n, f'DDR{nm} zerado')
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(n, f'le a porta {nm} = {x:02X}')
        o += [solta(P)]+W(3+n, 255, f'porta {nm} toda saida')
        for x in AND1: o += W(n, x, f'porta {nm} = {x:02X}')
        o += R_(n)+W(n, 0x55)+R_(n)+W(3+n, 0x0F, 'metade saida')+R_(3+n)+[(kv(P[4:], 0xA), '')]+R_(n)+[solta(P)]+W(3+n, 0xA0)+R_(3+n)+W(3+n, 0)
    return o+W(3, 255)+W(4, 255)+W(5, 255)+[({21:0}, 'reset solta tudo'),{21:1}]
Chip('6523', 40, M6525, 1, 20, 'interface de 3 portas', clk={18:'K'}, rot=r6525, bus=nb, **F6)
Chip('6525', 40, M6525, 1, 20, 'interface de 3 portas: modo 0; o modo de interrupcao nao e testado', clk={18:'K'}, rot=r6525, bus=nb, **F6)
# ------------------------------------------------------------ 6529
class M6529(M):
    P = A7_; D = seq(18,11); ent = P+D+(1,19); sai = P+D; bi = sai
    def zera(s): s.q = [None]*8
    def passo(s, p):
        if not p[19] and not p[1]: s.q = [p[i] for i in s.D]
        r = {i: 'L' if q == 0 else None if q is None or p[i] is not None else 'H' for i, q in zip(s.P, s.q)}      # nivel alto: so um pull-up
        le = not p[19] and p[1]
        for d, i, q in zip(s.D, s.P, s.q): r[d] = 'Z' if not le else 'L' if q == 0 or p[i] == 0 else None if q is None else 'H'
        return r
def r6529():
    m = M6529; W = lambda x, c='': [({**kv(m.D, x), 1:0}, ''), ({19:'K'}, c)]; R_ = lambda c='': [({**solta(m.D), 1:1}, ''), ({19:0}, c), {19:1}]
    o = [({1:1,19:1,**solta(m.P+m.D)}, '')]
    for x in AND1: o += W(x, f'porta = {x:02X}')+R_()
    o += W(255, 'tudo em 1: serve de entrada')
    for x in (0,1,2,4,8,16,32,64,128): o += [({i: 0 if x >> k & 1 else '.' for k, i in enumerate(m.P)}, '')]+R_('le a porta')
    return o+[solta(m.P)]
Chip('6529', 20, M6529, 10, 20, 'porta simples de 8 bits', clk={19:'K'}, rot=r6529, bus=nb, **F6)
# ------------------------------------------------------------ 6520 / 65C21: mesma logica do 6821
Chip('6520_X', 40, M6821, 1, 20, 'EXPERIMENTAL (pulso de clock maximo de 25 us). PIA: 2 portas de 8 bits', clk={25:'C'}, rot=r6821, bus=nb, **F6X)
class M65C21(M6821):                                  # portas tem pull-up: entrada solta nao e Z garantido
    def passo(s, p): r = super().passo(p); return {k: None if x == 'Z' and k in s.PA+s.PB else x for k, x in r.items()}
Chip('R65C21', 40, M65C21, 1, 20, 'PIA CMOS: 2 portas de 8 bits', clk={25:'C'}, rot=r6821, bus=nb, **F6)
# ------------------------------------------------------------ 6522 / 65C22
class M6522(B68):
    PA, PB = A7_, B7_; D = seq(33,26); E, RW = 25, 22; A = (38,37,36,35); ent = D+PA+PB+(18,19,22,23,24,25,34,39,40); ent = ent+A; sai = D+PA+PB+(19,21,39); bi = D+PA+PB+(19,39)
    def zera(s): s.q = [None]*32; s.pcr = s.acr = s.ier = None; s.f = [None]*7; s.t = {1:None, 2:None}; s.l = {1:None, 2:None}; s.pd = set()    # q: ORA DDRA ORB DDRB
    def sel(s, p): return p[24] and not p[23] and p[34]
    def reg(s, p): return num(p, s.A)
    def limpa(s, *k):
        for i in k: s.f[i] = 0; s.pd.discard(i)
    def escreve(s, r, x):
        if r in (1, 15): s.q[0:8] = bitsde(x)
        elif r == 0: s.q[16:24] = bitsde(x)
        elif r == 2: s.q[24:32] = bitsde(x)
        elif r == 3: s.q[8:16] = bitsde(x)
        elif r in (4, 6): s.l[1] = x
        elif r == 8: s.l[2] = x
        elif r == 5: s.t[1] = None if x is None or s.l[1] is None else [s.l[1] | x << 8, 1]; s.limpa(6); s.novo = 1
        elif r == 9: s.t[2] = None if x is None or s.l[2] is None else [s.l[2] | x << 8, 1]; s.limpa(5); s.novo2 = 1
        elif r == 11: s.acr = x
        elif r == 12: s.pcr = x
        elif r == 13:
            for k in range(7):
                if x is None: s.f[k] = None
                elif x >> k & 1: s.limpa(k)
        elif r == 14: s.ier = None if x is None or s.ier is None else (s.ier | x & 127) if x & 128 else s.ier & ~x
        if r == 1: s.limpa(1, 0)
        if r == 0: s.limpa(4, 3)
    def depois(s, r, p):
        if r == 1: s.limpa(1, 0)
        elif r == 0: s.limpa(4, 3)
        elif r == 4: s.limpa(6)
        elif r == 8: s.limpa(5)
    def irq(s):
        if s.ier is None or None in [s.f[k] for k in range(7) if s.ier >> k & 1]: return None
        return int(any(s.f[k] for k in range(7) if s.ier >> k & 1))
    def le(s, r, p):
        if r in (1, 15): return s.mist([p[i] if not d else q for i, d, q in zip(s.PA, s.q[8:16], s.q[0:8])], s.q[8:16])
        if r == 0: return s.mist([p[i] if not d else q for i, d, q in zip(s.PB, s.q[24:32], s.q[16:24])], s.q[24:32])
        if r == 2: return val(s.q[24:32])
        if r == 3: return val(s.q[8:16])
        if r in (6,): return s.l[1]
        if r == 11: return s.acr
        if r == 12: return s.pcr
        if r == 13: i = s.irq(); return None if i is None or None in s.f else val(s.f) | i << 7
        return None
    def mist(s, l, d): return None if None in d else val(l)
    def passo(s, p):
        s.f = list(s.f); s.t = {k: x and list(x) for k, x in s.t.items()}; s.l = dict(s.l); s.pd = set(s.pd); s.novo = s.novo2 = 0
        if s.desce(p, 25):
            for k in s.pd: s.f[k] = 1
            s.pd = set()
        s.ev(p)
        if not p[34]: s.q = [0]*32; s.pcr = s.acr = s.ier = 0; s.f = [0]*7; s.pd = set(); s.t = {1:None, 2:None}
        elif s.desce(p, 25):
            for n, k, nv in ((1,6,s.novo),(2,5,s.novo2)):
                t = s.t[n]
                if t and not nv and t[1] and s.acr is not None:
                    t[0] -= 1
                    if t[0] <= 0: s.f[k] = None            # tolerancia: afirma so 4 ciclos depois
                    if t[0] <= -4: s.f[k] = 1; t[1] = 0
        if s.pcr is not None:
            for k, i, pol, lig in ((1,40,s.pcr & 1,1),(0,39,s.pcr >> 2 & 1,not s.pcr & 8),(4,18,s.pcr >> 4 & 1,1),(3,19,s.pcr >> 6 & 1,not s.pcr & 128)):
                a, z = s.ant.get(i), p[i]
                if lig and p[34] and a is not None and z is not None and a != z and z == pol: s.pd.add(k)
        r = s.dados(p)
        for P, o in ((s.PA,0),(s.PB,16)):
            for k, i in enumerate(P): r[i] = b(s.q[o+k]) if s.q[o+8+k] else None
        for i, sh in ((39,1),(19,5)):
            c = None if s.pcr is None else s.pcr >> sh & 7; r[i] = 'L' if c == 6 else 'H' if c == 7 else None
        i = s.irq(); r[21] = None if i is None or (s.pd and s.ier) else 'L' if i else 'Z'
        return r
def r6522():
    m = M6522; W, R_, ID = ciclo(m, m.A, 24, 0); ck = [{25:'C'}]*3
    o = [({34:0,24:1,23:0,22:1,25:0,18:0,19:0,39:0,40:0,**solta(m.D+m.PA+m.PB)}, 'reset'),{25:'C'},{25:'C'},{34:1}]
    for r, t in ((2,'DDRB'),(3,'DDRA'),(11,'ACR'),(12,'PCR')): o += R_(r, t+' zerado')
    for rd, rp, P, n in ((3,1,m.PA,'A'),(2,0,m.PB,'B')):
        o += W(rd, 0xA5)+R_(rd)+W(rd, 0x5A)+R_(rd)+W(rp, 0)+W(rd, 255, f'porta {n} toda saida')
        for x in AND1: o += W(rp, x, f'porta {n} = {x:02X}')
        o += R_(rp)+W(rp, 0x55)+R_(rp)+W(rd, 0, f'porta {n} toda entrada')
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(rp, f'le a porta {n} = {x:02X}')
        o += [solta(P)]+W(rp, 0x3C)+W(rd, 0x0F, 'metade saida')+[(kv(P[4:], 0xA), '')]+R_(rp)+[solta(P)]
    for x in (0x55,0xAA): o += W(6, x, 'latch do timer 1')+R_(6)
    o += W(11, 0x40)+R_(11)+W(11, 0)+W(12, 0x11)+R_(12)+W(12, 0)
    # interrupcoes: IFR/IER
    for k, pin, pcr in ((1,40,1),(4,18,16),(0,39,4),(3,19,64)):
        nm = {1:'CA1',4:'CB1',0:'CA2',3:'CB2'}[k]; rp = 1 if k < 2 else 0
        for pol in (1, 0):
            o += [({**solta(m.D),22:1,**kv(m.A, 3)}, ''),({pin:1-pol}, '')]+ck+W(12, pcr if pol else 0, f'{nm}, borda de ' + ('subida' if pol else 'descida'))+W(13, 0x7F)+W(14, 0x80 | 1 << k, 'IER')+R_(13, 'sem pedido')
            o += [({pin:pol}, 'borda ativa')]+ck+R_(13, 'flag e /IRQ')+(R_(rp, 'ler a porta limpa a flag') if pol else W(13, 1 << k, 'limpa pelo IFR'))+R_(13)+W(14, 1 << k)
    o += [({39:'.',19:'.'}, '')]
    for x, t in ((0xCC,'CA2 e CB2 em 0'),(0xEE,'CA2 e CB2 em 1'),(0xCE,''),(0xEC,'')): o += W(12, x, t)
    # timers
    for l, h, rl, k, nm in ((4,5,4,6,'1'),(8,9,8,5,'2')):
        o += W(14, 0x80 | 1 << k)+W(l, 12, f'timer {nm} = 12')+W(h, 0, 'dispara')+R_(13, 'ainda contando')+[{25:'C'}]*18+R_(13, 'terminou: flag e /IRQ')+R_(rl, 'ler o byte baixo limpa')+R_(13)+W(14, 1 << k)
    o += W(12, 0)+[({39:0,19:0}, '')]
    for k, x in ((24,0),(23,1)): o += [({22:1,**solta(m.D),**kv(m.A, 3),k:x},''),({25:1},f'chip select do pino {k} desativa'),{25:0},{k:1-x}]
    return o+[({34:0}, 'reset'),{25:'C'},{34:1}]+R_(3)
Chip('6522_X', 40, M6522, 1, 20, 'EXPERIMENTAL (pulso de clock maximo de 25 us). VIA: portas, interrupcoes e timers; nao testa o shift register', clk={25:'C'}, rot=r6522, bus=nb, **F6X)
Chip('R65C22', 40, M6522, 1, 20, 'VIA CMOS: portas, interrupcoes e timers; nao testa o shift register', clk={25:'C'}, rot=r6522, bus=nb, **F6)
# ------------------------------------------------------------ 6526
class M6526(B68):
    PA, PB = A7_, B7_; D = seq(33,26); E, RW = 25, 22; A = (38,37,36,35); ent = D+PA+PB+(19,22,23,24,25,34,39,40)+A; sai = D+PA+PB+(18,21); bi = D+PA+PB
    def zera(s): s.q = [None]*32; s.fl = s.msk = None; s.t = None; s.lo = None; s.pc = None
    def sel(s, p): return not p[23] and p[34]
    def reg(s, p): return num(p, s.A)
    def escreve(s, r, x):
        if r < 4: s.q[8*r:8*r+8] = bitsde(x)
        elif r == 4: s.lo = x
        elif r == 5: s.hi = x
        elif r == 13: s.msk = None if x is None or s.msk is None else s.msk | x & 31 if x & 128 else s.msk & ~x
        elif r == 14: s.t = None if None in (x, s.lo) or not x & 1 else (s.lo | (s.hi or 0) << 8)+1
        s.toca = r == 1
    def depois(s, r, p):
        if r == 13: s.fl = 0
        s.toca = r == 1
    hi = 0; toca = 0; dv = 0
    def le(s, r, p):
        if r < 2: P = (s.PA, s.PB)[r]; d = s.q[16+8*r:24+8*r]; return None if None in d else val([q if e else p[i] for q, e, i in zip(s.q[8*r:8*r+8], d, P)])
        if r < 4: return val(s.q[8*r:8*r+8])
        if r == 13: return None if None in (s.fl, s.msk) or s.dv else s.fl | (128 if s.fl & s.msk else 0)
        return None
    def passo(s, p):
        s.toca = 0; s.ev(p)
        if not p[34]: s.q = [0]*32; s.fl = s.msk = 0; s.t = None; s.lo = 255; s.hi = 255; s.pc = 1; s.dv = 0
        elif s.desce(p, 25):
            if s.pc is not None: s.pc = 0 if s.toca else 1
            if s.t is not None:
                s.t -= 1; s.dv = -4 < s.t <= 1
                if s.t <= -4 and s.fl is not None: s.fl |= 1; s.t = None; s.dv = 0
            if s.ff == 0 and s.fl is not None: s.fl |= 16
            s.ff = None
        if s.desce(p, 24) and p[34]: s.ff = 0
        r = s.dados(p)
        for P, o in ((s.PA,0),(s.PB,8)):
            for k, i in enumerate(P): r[i] = b(s.q[o+k]) if s.q[16+o+k] else None
        r[18] = 'H' if s.pc else None
        r[21] = None if None in (s.fl, s.msk) or s.ff == 0 or s.dv else 'L' if s.fl & s.msk else 'Z'
        return r
    ff = None
def r6526():
    m = M6526; W, R_, ID = ciclo(m, m.A, 23, 1); ck = [{25:'C'}]*3
    o = [({34:0,23:0,22:1,25:0,19:0,24:1,39:1,40:1,**solta(m.D+m.PA+m.PB)}, 'reset'),{25:'C'},{25:'C'},{34:1}]
    for rd, rp, P, n in ((2,0,m.PA,'A'),(3,1,m.PB,'B')):
        o += R_(rd, f'DDR{n} zerado')+W(rd, 0xA5)+R_(rd)+W(rd, 0x5A)+R_(rd)+W(rp, 0)+W(rd, 255, f'porta {n} toda saida')
        for x in AND1: o += W(rp, x, f'porta {n} = {x:02X}')
        o += R_(rp)+W(rp, 0x55)+R_(rp)+W(rd, 0, f'porta {n} toda entrada')
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(rp, f'le a porta {n} = {x:02X}')
        o += [solta(P)]
    o += R_(13)+W(13, 0x90, 'libera a interrupcao de /FLAG')+R_(13)+[({24:0}, '/FLAG desce')]+ck+R_(13, 'le e limpa')+R_(13)+[{24:1}]+W(13, 0x10)+[({**solta(m.D),22:1,**kv(m.A, 2)}, ''),({24:0}, 'mascarado')]+ck+R_(13)+[{24:1}]
    o += W(13, 0x81, 'timer A = 12')+W(4, 12)+W(5, 0)+W(14, 0x19, 'dispara, um ciclo so')+R_(13, 'ainda contando')+[{25:'C'}]*24+R_(13, 'terminou')+R_(13)
    return o+[({22:1,**solta(m.D),**kv(m.A, 2),23:1},''),({25:1},'/CS alto: Z'),{25:0},{23:0}]
Chip('6526_X', 40, M6526, 1, 20, 'EXPERIMENTAL (ciclo maximo de 20 us). CIA: portas, /FLAG e timer A; nao testa TOD nem serial', clk={25:'C'}, rot=r6526, bus=nb, **F6X)
# ------------------------------------------------------------ 6532
class M6532(B68):
    PA, PB = seq(8,15), (24,23,22,21,19,18,17,16); D = seq(33,26); E, RW = 39, 35; A = (7,6,5,4,3,2,40); ent = D+PA+PB+A+(34,35,36,37,38,39); sai = D+PA+PB+(25,); bi = D+PA+PB
    def zera(s): s.q = [None]*1056; s.pol = s.en = None; s.f6 = None; s.t = None; s.f7 = None; s.te = 0
    def sel(s, p): return p[38] and not p[37] and p[34]
    def reg(s, p): return num(p, s.A) | p[36] << 7
    def escreve(s, r, x):
        if not r & 128: s.q[8*r:8*r+8] = bitsde(x)
        elif not r & 4: k = 1024+8*(r & 3); s.q[k:k+8] = bitsde(x)
        elif r & 16: s.t = None if x is None else (x+1)*(1,8,64,1024)[r & 3]; s.f7 = 0; s.te = r >> 3 & 1
        else: s.pol = r & 1; s.en = r >> 1 & 1
    def le(s, r, p):
        if not r & 128: return s.q[8*r:8*r+8]
        if not r & 4:
            k = 1024+8*(r & 3)
            if r & 1: return s.q[k:k+8]
            P = (s.PA, s.PB)[r >> 1 & 1]; return [None if d is None else q if d else p[i] for i, q, d in zip(P, s.q[k:k+8], s.q[k+8:k+16])]
        if r & 1: return [0]*6+[s.f6, s.f7]
    def depois(s, r, p):
        if r & 128 and r & 4:
            if r & 1: s.f6 = 0
            else: s.f7 = 0 if s.t is None else s.f7
    def dados(s, p):
        if p[s.E] and p[s.RW] and s.sel(p): x = s.le(s.reg(p), p); return bt(s.D, x) if x else dict.fromkeys(s.D)
        return dict.fromkeys(s.D, 'Z' if not (p[s.E] and s.sel(p)) else None)
    def passo(s, p):
        t0 = s.t; s.ev(p)
        if not p[34]: s.q[1024:] = [0]*32; s.pol = s.en = 0
        elif s.desce(p, 39) and s.t is not None and s.t is t0:
            s.t -= 1
            if s.t <= 1: s.f7 = None
            if s.t <= -4: s.f7 = 1; s.t = None
        a, z = s.ant.get(15), p[15]
        if None not in (a, z, s.pol) and a != z and z == s.pol: s.f6 = 1
        elif a != z and None in (a, z): s.f6 = None if s.f6 != 1 else 1
        r = s.dados(p)
        for P, o in ((s.PA,1024),(s.PB,1040)):
            for k, i in enumerate(P): r[i] = b(s.q[o+k]) if s.q[o+8+k] else None
        l = [f for f, e in ((s.f6, s.en), (s.f7, s.te)) if e]
        r[25] = None if s.en is None or None in l else 'L' if any(l) else 'Z'
        return r
class M6532R(M6532): fbits = range(1024)
class M6532P(M6532): fbits = range(1024, 1056)
i32 = [({34:0,38:1,37:0,36:1,35:1,39:0,**{i:0 for i in M6532.A},**solta(M6532.D+M6532.PA+M6532.PB)}, 'reset'),{39:'C'},{39:'C'},{34:1}]
def r6532r():
    m = M6532; W, R_, ID = ciclo(m, m.A+(36,), 38, 0); o = list(i32)
    for inv, L in ((0, range(128)), (255, range(118))):
        for a in L: o += W(a, PAD(a) ^ inv, ('complemento' if inv else 'grava a RAM') if a == 0 else '')
        for a in L: o += R_(a, 'le a RAM' if a == 0 else '')
    return o
def r6532p():
    m = M6532; W, R_, ID = ciclo(m, m.A+(36,), 38, 0); o = list(i32); I_ = 128
    for d, P, n in ((0,m.PA,'A'),(2,m.PB,'B')):
        o += R_(I_+d+1, f'DDR{n} zerado')+W(I_+d+1, 0xA5)+R_(I_+d+1)+W(I_+d+1, 0x5A)+R_(I_+d+1)+W(I_+d, 0)+W(I_+d+1, 255, f'porta {n} toda saida')
        for x in AND1: o += W(I_+d, x, f'porta {n} = {x:02X}')
        o += R_(I_+d)+W(I_+d, 0x55)+R_(I_+d)+W(I_+d+1, 0, f'porta {n} toda entrada')
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(I_+d, f'le a porta {n} = {x:02X}')
        o += [solta(P)]
    o += W(I_+0x14, 200, 'timer parado longe do fim')
    for pol in (0, 1):
        o += [({15:1-pol}, '')]+W(I_+4+2+pol, 0, 'PA7: borda de ' + ('subida' if pol else 'descida'))+R_(I_+5, 'limpa a flag')+R_(I_+5)+[({15:pol}, 'borda ativa: /IRQ')]+R_(I_+5)+R_(I_+5)
    o += W(I_+4, 0)
    for r, x, n in ((0x1C,10,'1T'),(0x1D,2,'8T')): o += W(I_+r, x, f'timer {n} = {x}')+R_(I_+5, 'ainda contando')+[solta(m.D)]+[{39:'C'}]*((x+1)*(1,8)[r & 1]+5)+R_(I_+5, 'terminou: /IRQ')+R_(I_+4, 'ler o timer limpa')+R_(I_+5)
    for k, x in ((38,0),(37,1)): o += [({35:1,**solta(m.D),**kv(m.A, 1),36:1,k:x},''),({39:1},f'chip select do pino {k} desativa'),{39:0},{k:1-x}]
    return o
Chip('6532_RAM_X', 40, M6532R, 1, 20, 'EXPERIMENTAL (ciclo maximo de 20 us). RIOT: RAM 128x8', clk={39:'C'}, rot=r6532r, bus=nb, **F6X)
Chip('6532_PORTAS_X', 40, M6532P, 1, 20, 'EXPERIMENTAL (ciclo maximo de 20 us). RIOT: portas, borda de PA7 e timer', clk={39:'C'}, rot=r6532p, bus=nb, **F6X)
Chip('6545_1_X', 40, M6845, 1, 20, 'EXPERIMENTAL (ciclo maximo de 40 us). CRTC: registro do cursor e saidas em reset; nao testa a varredura', clk={23:'C',21:'C'}, rot=r6845, bus=nb, **F6X)
# ------------------------------------------------------------ 6551 / 65C51
class M6551(B68):
    D = seq(18,25); E, RW = 27, 28; A = (13,14); ent = D+A+(2,3,4,6,9,12,16,17,27,28); sai = D+(8,11,26); bi = D
    def zera(s): s.q = [None]*16; s.vis = 0; s.md = None      # comando, controle
    def sel(s, p): return p[2] and not p[3] and p[4]
    def reg(s, p): return num(p, s.A)
    def escreve(s, r, x):
        if r > 1: s.q[8*(r-2):8*(r-2)+8] = bitsde(x)
        elif r == 1: s.q[0:5] = [None]*5
        s.vis = 0
    def le(s, r, p):
        if r > 1: return s.q[8*(r-2):8*(r-2)+8]
        if r == 1 and s.vis and s.q[0] == 0: return [None]*5+[p[16], p[17], 0]
    def dados(s, p):
        if p[s.E] and p[s.RW] and s.sel(p): x = s.le(s.reg(p), p); return bt(s.D, x) if x else dict.fromkeys(s.D)
        return dict.fromkeys(s.D, 'Z' if not (p[s.E] and s.sel(p)) else None)
    def depois(s, r, p):
        if r == 1: s.vis = 1
    def passo(s, p):
        s.ev(p)
        if s.md != (p[16], p[17]): s.md = (p[16], p[17]); s.vis = 0
        if not p[4]: s.q = [None]*16; s.vis = 0
        r = s.dados(p); q = s.q; r[11] = None if q[0] is None else b(not q[0]); r[8] = None if None in q[2:4] else b(not (q[2] or q[3]))
        r[26] = 'Z' if s.vis and q[0] == 0 else None; return r
def r6551():
    m = M6551; W, R_, ID = ciclo(m, m.A, 2, 0); o = [({4:0,2:1,3:0,28:1,27:0,6:0,9:0,12:1,16:0,17:0,**kv(m.A, 0),**solta(m.D)}, 'reset'),{27:'C'},{27:'C'},{4:1}]
    for x in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += W(3, x, f'controle = {x:02X}')+R_(3)
    o += W(3, 0)
    for x, t in ((0x02,'/DTR alto, /RTS alto'),(0x03,'/DTR baixo'),(0x0A,'/RTS baixo'),(0x06,''),(0x0E,'break'),(0x22,'paridade'),(0xC2,''),(0x62,''),(0xA2,''),(0x12,'eco')): o += W(2, x, t)+R_(2)
    o += W(2, 2)
    for a, z in ((0,0),(1,0),(0,1),(1,1),(0,0)): o += [({16:a,17:z}, f'/DCD = {a}, /DSR = {z}')]+R_(1)+R_(1, 'status')
    for k, x in ((2,0),(3,1)): o += [({28:1,**solta(m.D),**kv(m.A, 3),k:x},''),({27:1},f'chip select do pino {k} desativa'),{27:0},{k:1-x}]
    return o
Chip('6551_X', 28, M6551, 1, 15, 'EXPERIMENTAL (ciclo maximo de 40 us). ACIA: registros e sinais de modem; nao testa a serial', clk={27:'C'}, rot=r6551, bus=nb, **F6X)
Chip('R65C51', 28, M6551, 1, 15, 'ACIA CMOS: registros e sinais de modem; nao testa a serial', clk={27:'C'}, rot=r6551, bus=nb, **F6)
# ------------------------------------------------------------ displays de 7 segmentos: os LEDs sao os "condutores"
class DISP(M):
    SEG = dict(a=7, b=6, c=4, d=2, e=1, f=9, g=10, dp=5); COM = (3, 8); ent = tuple(range(1,11)); sai = ent; bi = ent; ac = 1
    def passo(s, p):
        c = next((p[i] for i in s.COM if p[i] is not None), None); r = dict.fromkeys(s.ent)
        if s.ac: r.update({i: 'H' if c == 1 and p[i] is None else None for i in s.SEG.values()})
        r.update({i: 'H' if p[i] is None and (c == 1 or (not s.ac and any(p[k] == 1 for k in s.SEG.values()))) else None for i in s.COM})
        return r
class DISPC(DISP): ac = 0
def rdisp(m):
    z = solta(m.ent)
    if m.ac: return [({**z, 3:1}, 'comum em 3: todos os segmentos conduzem'), ({**z, 8:1}, 'comum em 8')]
    return [({**z, i:1}, 'segmento '+n) for n, i in m.SEG.items()]
DP = dict(ttl=False, cmos=True, fam='DISP', so_rot=True)
Chip('DISP7_ANODO', 10, DISP, (), (), 'display de 7 segmentos, anodo comum: e d com c dp / b a com f g', rot=lambda: rdisp(DISP), bus=nb, **DP)
Chip('DISP7_CATODO', 10, DISPC, (), (), 'display de 7 segmentos, catodo comum: e d com c dp / b a com f g', rot=lambda: rdisp(DISPC), bus=nb, **DP)
