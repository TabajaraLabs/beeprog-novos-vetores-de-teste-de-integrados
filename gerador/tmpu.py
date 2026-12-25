"""Perifericos e memorias de microprocessador - databook Motorola DL139 (1988), vol. 2."""
from fab import *
T = dict(ttl=True, cmos=False, fam='MPU', so_rot=True, vmax=1000)
CM = {**T, 'ttl':False, 'cmos':True}                 # entrada em alto pede mais que o '1' de 2,9 V do modo TTL
def by(p, l):                                     # byte de uma lista de pinos (LSB primeiro); None se algum estiver solto
    v = [p[i] for i in l]; return None if None in v else sum(x << k for k, x in enumerate(v))
def sai8(l, x): return {o: None if x is None else b(x >> k & 1) for k, o in enumerate(l)}
def solta(l): return {i: '.' for i in l}
def bitsde(x, n=8): return [None]*n if x is None else [x >> k & 1 for k in range(n)]
def val(l): return None if None in l else sum(x << k for k, x in enumerate(l))
PAD = lambda a: (a * 37 + 0x5B) & 255                # dado que depende do endereco
# ------------------------------------------------------------ MCM6810
class M6810(M):
    D = tuple(range(2,10)); A = (23,22,21,20,19,18,17); ent = D+(10,11,12,13,14,15,16)+A; sai = D; bi = D
    def zera(s): s.q = [None]*1024
    def passo(s, p):
        sel = p[10] and p[13] and not (p[11] or p[12] or p[14] or p[15]); a = 8*by(p, s.A)
        if sel and not p[16]: s.q[a:a+8] = [p[i] for i in s.D]; return dict.fromkeys(s.D)
        if sel: return {o: b(x) for o, x in zip(s.D, s.q[a:a+8])}
        return dict.fromkeys(s.D, 'Z')
def r6810():
    D_, A_ = M6810.D, M6810.A; o = [({10:0,13:1,11:0,12:0,14:0,15:0,16:1,**solta(D_)},'desativada: saidas em Z')]
    for inv, t in ((0,'grava'),(255,'grava o complemento')):
        o += [{10:0}] + [({16:0,**kv(A_,a),**kv(D_,PAD(a)^inv),10:'C'}, t if a == 0 else '') for a in range(128)] + [({16:1,**solta(D_)},''),({10:1,**kv(A_,0)},'le')] + [kv(A_,a) for a in range(1,128)]
    for k, x in ((10,0),(11,1),(12,1),(13,0),(14,1),(15,1)): o += [({k:x},f'chip select do pino {k} desativa'),{k:1-x}]
    return o
Chip('MCM6810', 24, M6810, 1, 24, 'RAM 128x8', clk={10:'C'}, rot=r6810, bus=lambda p: (), **T)
# ------------------------------------------------------------ barramento 6800: E, R/W, CS, RS
class B68(M):
    """escreve(reg,x) na descida de E; le(reg,p) -> byte com E alto; depois(reg) = efeito da leitura."""
    def ev(s, p):
        a = s.ant; r = None
        if s.desce(p, s.E) and s.sel(a):
            if a[s.RW]: s.depois(s.reg(a), a)
            else: s.escreve(s.reg(a), by(a, s.D))
        s.idle = getattr(s, 'idle', 0) + (1 if s.desce(p, s.E) and not s.sel(a) else 0)
    def dados(s, p):
        if p[s.E] and p[s.RW] and s.sel(p): return sai8(s.D, s.le(s.reg(p), p))
        return dict.fromkeys(s.D, 'Z' if not (p[s.E] and s.sel(p)) else None)
    def depois(s, r, p): pass
def ciclo(m, RS, cs, ncs):                          # devolve W(reg,x), R(reg), ocioso
    D_ = m.D
    W = lambda r, x, c='': [({m.RW:0, **kv(RS, r), **kv(D_, x), m.E:'C'}, c)]
    R_ = lambda r, c='': [({**solta(D_), m.RW:1, **kv(RS, r)}, ''), ({m.E:1}, c), {m.E:0}]
    ID = [({**solta(D_), m.RW:1, cs:ncs}, ''), {m.E:'C'}, {cs:1-ncs}]
    return W, R_, ID
# ------------------------------------------------------------ MC6821
class M6821(B68):
    D = tuple(range(33,25,-1)); PA = tuple(range(2,10)); PB = tuple(range(10,18)); E, RW = 25, 21
    ent = D+PA+PB+(18,19,21,22,23,24,25,34,35,36,39,40); sai = D+PA+PB+(19,37,38,39); bi = D+PA+PB+(19,39)
    def zera(s): s.q = [None]*44                     # ORA DDRA ORB DDRB (32) CRA CRB (12, bits 0-5)
    f = None
    def sel(s, p): return p[22] and p[24] and not p[23] and p[34]
    def reg(s, p): return p[36] + 2*p[35]
    def cr(s, l): return s.q[32+6*l:38+6*l]
    def escreve(s, r, x):
        l = r >> 1
        if r & 1: s.q[32+6*l:38+6*l] = bitsde(x, 6)
        elif s.cr(l)[2] is not None: k = 16*l + (0 if s.cr(l)[2] else 8); s.q[k:k+8] = bitsde(x)
    def le(s, r, p):
        l = r >> 1; c = s.cr(l)
        if r & 1:
            f = s.fl[2*l:2*l+2]
            if None in c or None in f: return None
            return val(c) | f[1] << 6 | f[0] << 7
        if c[2] is None: return None
        if not c[2]: return val(s.q[16*l+8:16*l+16])
        o = []
        for k, i in enumerate((s.PA, s.PB)[l]): d = s.q[16*l+8+k]; o.append(None if d is None else s.q[16*l+k] if d else p[i])
        return val(o)
    def depois(s, r, p):
        if not r & 1 and s.cr(r >> 1)[2]: s.fl[r & 2] = 0; s.fl[(r & 2)+1] = 0
    def passo(s, p):
        if not hasattr(s, 'fl'): s.fl = [None]*4; s.pronto = [0]*4
        s.ev(p)
        if not p[34]: s.q = [0]*44; s.fl = [0]*4; s.pronto = [0]*4
        elif s.desce(p, 25):                         # um E com a borda inativa arma o detector
            if not s.sel(s.ant): s.pronto = [1]*4
        for k, i, base, bt in ((0,40,0,0),(1,39,0,3),(2,18,1,0),(3,19,1,3)):
            c = s.cr(base)
            if None in c or (k & 1 and c[5]): continue
            a, z = s.ant.get(i), p[i]
            if a is not None and z is not None and a != z and z == c[bt+1]:
                s.fl[k] = 1 if s.pronto[k] else (s.fl[k] if s.fl[k] == 1 else None)
        r = s.dados(p)
        for l, P in ((0,s.PA),(1,s.PB)):
            for k, i in enumerate(P):
                d = s.q[16*l+8+k]; r[i] = None if d is None else b(s.q[16*l+k]) if d else ('Z' if l else None)
        for l, i, irq in ((0,39,38),(1,19,37)):
            c, f = s.cr(l), s.fl[2*l:2*l+2]
            r[i] = None if None in c or not c[5] or not c[4] else b(c[3])
            if None in c or None in f: r[irq] = None
            else: r[irq] = 'L' if f[0] and c[0] or f[1] and c[3] and not c[5] else 'Z'
        return r
def r6821():
    m = M6821; W, R_, ID = ciclo(m, (36,35), 22, 0); o = [({34:0,22:1,24:1,23:0,21:1,18:0,40:0,19:0,39:0,**solta(m.D+m.PA+m.PB)},'reset'),{25:'C'},{34:1}]
    for r in range(4): o += R_(r, f'registro {r} zerado')
    for l, P, n in ((0,m.PA,'A'),(2,m.PB,'B')):
        o += W(l, 0xA5, f'DDR{n}')+R_(l)+W(l, 0x5A)+R_(l)+W(l, 0xFF, f'porta {n} toda saida')+W(l+1, 4, 'escolhe o registro de dados')
        for x in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += W(l, x, f'porta {n} = {x:02X}')
        o += R_(l)+W(l, 0x55)+R_(l)+W(l+1, 0)+W(l, 0, f'porta {n} toda entrada')+W(l+1, 4)
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(l, f'le a porta {n} = {x:02X}')
        o += [solta(P)]+W(l+1, 0)+W(l, 0x0F, 'metade saida, metade entrada')+W(l+1, 4)+W(l, 0x3C)+[kv(P[4:], 0xA)]+R_(l)+[solta(P)]
    for l, c1, c2, n in ((0,40,39,'A'),(2,18,19,'B')):
        for cr, a, z, t in ((5,1,0,f'C{n}1 descida, IRQ ligada'),(7,0,1,f'C{n}1 subida, IRQ ligada'),(4,1,0,f'C{n}1 descida, IRQ desligada')):
            o += R_(l)+[({c1:a}, '')]+W(l+1, cr, t)+R_(l)+ID+[({c1:z}, 'borda ativa')]+R_(l+1, 'flag no bit 7')+R_(l, 'ler o dado limpa a flag')+R_(l+1)+ID
        for cr, a, z, t in ((0x0C,1,0,f'C{n}2 descida, IRQ ligada'),(0x1C,0,1,f'C{n}2 subida, IRQ ligada')):
            o += [({c2:a}, '')]+W(l+1, cr, t)+R_(l)+ID+[({c2:z}, 'borda ativa')]+R_(l+1, 'flag no bit 6')+R_(l)+R_(l+1)+ID
        o += [{c2:'.'}]+W(l+1, 0x34, f'C{n}2 saida em 0')+W(l+1, 0x3C, f'C{n}2 saida em 1')+W(l+1, 0x34)+R_(l+1)
    for k, x in ((22,0),(24,0),(23,1)): o += [({21:1,**solta(m.D),36:1,35:0,k:x},''),({25:1},f'chip select do pino {k} desativa'),{25:0},{k:1-x}]
    return o + [({34:0},'reset solta tudo'),{25:'C'},{34:1}]
for nm in ('MC6821','MC6820'): Chip(nm, 40, M6821, 1, 20, 'PIA: 2 portas de 8 bits; handshake automatico de CA2/CB2 nao testado', clk={25:'C'}, rot=r6821, bus=lambda p: (), **T)
# ------------------------------------------------------------ MC146818: barramento multiplexado, modo Motorola
class M146818(M):
    fbits = range(112, 512)
    D = tuple(range(4,12)); ent = D+(2,13,14,15,17,18,20,22); sai = D+(19,23); bi = D; extra = ()
    def zera(s): s.q = [None]*512; s.a = None; s.vrt = None
    def passo(s, p):
        a = s.ant
        if s.desce(p, 14): s.a = by(a, s.D)
        cs = not p[13] and p[18]
        if s.desce(p, 17) and not a[13] and p[18] and s.a is not None and s.a < 64:
            if not a[15]:
                if s.a >= 14: s.q[8*s.a:8*s.a+8] = [a[i] for i in s.D]
            elif s.a == 13 and p[22]: s.vrt = 1
        if not p[22]: s.vrt = 0
        r = dict.fromkeys(s.D, 'Z')
        if p[17] and not p[13]:
            r = dict.fromkeys(s.D)
            if p[15] and p[18] and s.a is not None:
                if 14 <= s.a < 64: r = {o: b(x) for o, x in zip(s.D, s.q[8*s.a:8*s.a+8])}
                elif s.a == 13: r = sai8(s.D, None if s.vrt is None else s.vrt << 7)
                elif s.a == 12 and s.rst: r = sai8(s.D, 0)
        if not p[18]: s.rst = 1
        return {**r, 19: 'Z' if s.rst else None, 23: 'L' if s.rst else None}
    rst = 0
def mux(m, AS, DS, RW):
    A_ = lambda a: [({**kv(m.D, a), RW:1, AS:'C'}, '')]
    W = lambda a, x, c='': [({**kv(m.D, a), AS:'C'}, c), ({RW:0, **kv(m.D, x), DS:'C'}, '')]
    R_ = lambda a, c='': [({**solta(m.D), RW:1}, ''), ({**kv(m.D, a), AS:'C'}, ''), ({**solta(m.D), DS:1}, c), {DS:0}]
    return W, R_
def r146818(m, x):
    def r():
        W, R_ = mux(m, 14, 17, 15); o = [({13:0,14:0,17:0,15:1,18:0,22:1,20:1,2:0,**x,**solta(m.D)},'reset'),{18:1}]
        for inv in (0, 255):
            for a in range(14, 64): o += W(a, PAD(a) ^ inv, 'grava a RAM' if a == 14 else '')
            for a in range(14, 64): o += R_(a, 'le a RAM' if a == 14 else '')
        o += R_(12, 'registro C: sem interrupcoes')+[({22:0},'PS baixo: perdeu a alimentacao'),{22:1}]+R_(13, 'VRT = 0')+R_(13, 'VRT volta a 1 depois de lido')
        return o+[({**kv(m.D, 20), 15:1, 14:'C'}, ''), ({13:1,**solta(m.D)}, ''), ({17:1}, '/CE alto: Z'), {17:0}, {13:0}]
    return r
Chip('MC146818', 24, M146818, 12, 24, 'relogio com RAM: testa a RAM, VRT e reset; nao testa o relogio', clk={14:'C',17:'C'}, rot=r146818(M146818, {}), bus=lambda p: (), **CM)
class M146818A(M146818): ent = M146818.ent+(16,)
Chip('MC146818A', 24, M146818A, 12, (1,24), 'relogio com RAM: testa a RAM, VRT e reset; nao testa o relogio', clk={14:'C',17:'C'}, rot=r146818(M146818A, {16:1}), bus=lambda p: (), **CM)
# ------------------------------------------------------------ MC146823
class M146823(M):
    D = tuple(range(12,20)); P = (tuple(range(4,12)), tuple(range(34,26,-1)), (3,2,1,39,38,37,36,35)); TODOS = P[0]+P[1]+P[2]
    ent = D+TODOS+(21,22,23,24,25); sai = D+TODOS+(26,); bi = D+TODOS
    def zera(s): s.q = [None]*48; s.a = None; s.cr = [None]*2; s.fsr = None; s.h = None      # 3 latches + 3 DDR
    def le(s, a, p):
        por = {0:0,1:0,2:0,3:1,12:1,13:1,4:2}
        if a in por:
            l = por[a]; o = []
            for k, i in enumerate(s.P[l]): d = s.q[24+8*l+k]; o.append(None if d is None else s.q[8*l+k] if d else p[i])
            return val(o)
        if a in (6,7,8): return val(s.q[24+8*(a-6):32+8*(a-6)])
        if a == 14: return None if s.h is None or None in s.cr else s.h | (0x80 if s.irq() else 0)
        return None
    def irq(s): return (s.h & 1 and s.cr[0] & 1) or (s.h & 2 and s.cr[1] & 1)
    def passo(s, p):
        a = s.ant
        if s.desce(p, 22): s.a = None if None in [a[i] for i in s.D[:4]] else by(a, s.D[:4])
        if s.desce(p, 24) and not a[21] and p[25] and s.a is not None:
            if a[23]:
                if s.h is not None and s.a in (0, 12): s.h &= ~(1 if s.a == 0 else 2)
            else:
                x = by(a, s.D); lt = {2:0,3:1,12:1,4:2}.get(s.a)
                if lt is not None: s.q[8*lt:8*lt+8] = bitsde(x)
                elif s.a in (6,7,8): k = 24+8*(s.a-6); s.q[k:k+8] = bitsde(x)
                elif s.a in (9,10): s.cr[s.a-9] = x
                elif s.a == 11: s.fsr = x
                if s.h is not None and s.a == 12: s.h &= ~2
        if not p[25]: s.q[24:48] = [0]*24; s.cr = [0]*2; s.fsr = 0; s.h = 0
        for l, i in ((0,38),(1,36)):                 # CA1 = PC4, CB1 = PC6
            if s.fsr and s.fsr >> (4+2*l) & 1 and s.cr[l] is not None and a.get(i) is not None and p[i] is not None and a[i] != p[i] and p[i] == (s.cr[l] >> 1 & 1): s.h |= 1 << l
        if p[24] and not p[21]: r = sai8(s.D, s.le(s.a, p)) if p[23] and p[25] and s.a is not None else dict.fromkeys(s.D)
        else: r = dict.fromkeys(s.D, 'Z')
        for l in range(3):
            for k, i in enumerate(s.P[l]):
                d = s.q[24+8*l+k]; mao = l == 2 and k > 3 and (s.fsr is None or s.fsr >> k & 1)
                r[i] = None if d is None or mao else b(s.q[8*l+k]) if d else 'Z'
        r[26] = None if s.h is None else 'L' if s.irq() else 'Z'; return r
def r146823():
    m = M146823; W, R_ = mux(m, 22, 24, 23); o = [({21:0,22:0,24:0,23:1,25:0,**solta(m.D+m.TODOS)},'reset: todas as portas em Z'),{25:1}]
    for l, P in enumerate(m.P):
        da, dd, n = (2,3,4)[l], 6+l, 'ABC'[l]
        o += R_(dd, f'DDR{n} zerado')+W(dd, 0xA5)+R_(dd)+W(dd, 0x5A)+R_(dd)+W(da, 0)+W(dd, 255, f'porta {n} toda saida')
        for x in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += W(da, x, f'porta {n} = {x:02X}')
        o += R_(da)+W(da, 0x55)+R_(da)+W(dd, 0, f'porta {n} toda entrada')
        for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(P, x), '')]+R_(da, f'le a porta {n} = {x:02X}')
        o += [solta(P)]+W(dd, 0x0F, 'metade saida, metade entrada')+W(da, 0x3C)+[kv(P[4:], 0xA)]+R_(da)+[solta(P)]
    o += W(8, 0)
    for l, i, cr, pd, f in ((0,38,9,0,0x10),(1,36,10,12,0x40)):
        for modo, x, z, t in ((1,1,0,'descida com IRQ'),(3,0,1,'subida com IRQ'),(0,1,0,'descida sem IRQ')):
            o += [({i:x}, '')]+W(cr, modo, f'C{"AB"[l]}1: {t}')+W(11, f)+R_(pd)+[({i:z}, 'borda ativa')]+R_(14, 'status')+R_(pd, 'ler o dado limpa o status')+R_(14)+W(11, 0)
        o += [{i:'.'}]
    return o+[({**kv(m.D, 2), 23:1, 22:'C'}, ''), ({21:1,**solta(m.D)}, ''), ({24:1}, '/CE alto: Z'), {24:0}, {21:0}, ({25:0}, 'reset solta tudo'), {25:1}]
Chip('MC146823', 40, M146823, 20, 40, 'interface paralela CMOS, 3 portas; saidas CA2/CB2 nao testadas', clk={22:'C',24:'C'}, rot=r146823, bus=lambda p: (), **CM)
# ------------------------------------------------------------ MC68HC24
class M68HC24(M):
    D = tuple(range(34,26,-1)); PB = (24,23,22,21,20,19,18,17); PC = tuple(range(7,15)); HI = (5,4,3,2)
    ent = D+PC+HI+(6,35,36,37,38,39,40); sai = D+PB+PC+(16,25); bi = D+PC
    def zera(s): s.q = [None]*24; s.a = None; s.cl = None; s.pio = None; s.f = s.lido = 0; s.st = 0; s.rc = 0; s.ini = None; s.on = 0; s.ck = 9
    def le(s, a, p):
        if a == 2: return s.pio | (s.f << 7)
        if a == 3:
            o = []
            for k, i in enumerate(s.PC): d = s.q[16+k]; o.append(None if d is None else s.q[8+k] if d else p[i])
            return val(o)
        return {4: val(s.q[0:8]), 5: s.cl, 7: val(s.q[16:24]), 0x3C: 0, 0x3D: s.ini}.get(a)
    def passo(s, p):
        a = s.ant
        if s.desce(p, 38): s.a = by(a, s.D)
        if s.sobe(p, 37): s.on = not a[40] and s.ini is not None and by(a, s.HI) == s.ini and s.a in (2,3,4,5,7,0x3C,0x3D)
        if s.desce(p, 37):
            s.ck += 1
            if not p[35]: s.rc += 1
            if s.st: s.st -= 1
            if s.on and p[35] and s.pio is not None:
                if a[36]:
                    if s.a == 2: s.lido = s.f
                    if s.a == 5 and s.lido: s.f = s.lido = 0
                else:
                    x = by(a, s.D)
                    if s.a == 2 and x is not None: s.pio = x & 0x7F
                    if s.a in (3, 5): s.q[8:16] = bitsde(x)
                    if s.a == 4: s.q[0:8] = bitsde(x); s.st = 5
                    if s.a == 7: s.q[16:24] = bitsde(x)
            s.on = 0 if not p[37] else s.on
        if not p[35] and s.rc >= 2: s.q = [0]*24; s.pio = 3; s.f = s.lido = 0; s.ini = 1; s.st = 0
        if p[35]: s.rc = 0
        if s.pio is not None and a[6] != p[6] and p[6] == (s.pio >> 1 & 1) and p[35]:
            s.f = 1; o = []
            for k, i in enumerate(s.PC): o.append(s.q[8+k] if s.q[16+k] else p[i])
            s.cl = val(o)
        if p[37] and s.on: r = sai8(s.D, s.le(s.a, p)) if p[36] else dict.fromkeys(s.D)
        else: r = dict.fromkeys(s.D, 'Z' if s.pio is not None else None)
        r.update({o: b(x) for o, x in zip(s.PB, s.q[0:8])})
        for k, i in enumerate(s.PC):
            d = s.q[16+k]; x = s.q[8+k]; r[i] = None if d is None or s.pio is None else 'Z' if not d else oc(x) if s.pio >> 5 & 1 else b(x)
        r[16] = None if s.st or s.pio is None else 'L'; r[25] = None if s.pio is None else 'L' if s.f and s.pio >> 6 & 1 else 'Z'
        return r
def r68hc24():
    m = M68HC24; W, R_ = mux(m, 38, 37, 36); ocio = [({40:1,**solta(m.D)}, '')]+[{37:'C'}]*4+[{40:0}]
    o = [({35:0,39:1,40:0,36:1,37:0,38:0,6:0,5:1,4:0,3:0,2:0,**solta(m.D+m.PC)},'reset')]+[{37:'C'}]*4+[({35:1},'')]
    for a, t in ((2,'PIOC = 03'),(3,''),(7,'DDRC = 00'),(4,'PORTB = 00'),(0x3C,'HPRIO = 00'),(0x3D,'INIT = 01')):
        if a != 3: o += R_(a, t)
    for x in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += W(4, x, f'porta B = {x:02X}')
    o += R_(4)+W(4, 0x55)+R_(4)+ocio+W(7, 0xA5)+R_(7)+W(7, 0x5A)+R_(7)+W(3, 0)+W(7, 255, 'porta C toda saida')
    for x in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += W(3, x, f'porta C = {x:02X}')
    o += R_(3)+W(2, 0x23, 'saidas em dreno aberto')+W(3, 0x0F)+W(3, 0xF0)+W(2, 3)+W(7, 0, 'porta C toda entrada')
    for x in (0,255,0x55,0xAA,0x33,0x0F): o += [(kv(m.PC, x), '')]+R_(3, f'le a porta C = {x:02X}')
    o += W(2, 0x43, 'STRA na subida, IRQ ligada')+ocio+[({6:1}, 'borda em STRA')]+ocio+[kv(m.PC, 0xF0)]+R_(2, 'flag STAF')+R_(5, 'dado guardado')+ocio+R_(2, 'flag limpa')
    o += W(2, 0x41, 'STRA na descida')+ocio+[({6:0}, 'borda em STRA')]+ocio+[kv(m.PC, 0x55)]+R_(2)+R_(5)+ocio+R_(2)+W(2, 3)+[solta(m.PC)]
    o += [({**kv(m.D, 4), 36:1, 38:'C'}, ''), ({40:1,**solta(m.D)}, ''), ({37:1}, '/CS alto: Z'), {37:0}, {40:0}]
    for i in m.HI: x = 0 if i == 5 else 1; o += [({**kv(m.D, 4), 36:1, 38:'C'}, ''), ({i:x,**solta(m.D)}, ''), ({37:1}, f'endereco errado no pino {i}: Z'), {37:0}, {i:1-x}]
    return o
Chip('MC68HC24', 40, M68HC24, (1,26), 15, 'portas B e C do 68HC11; handshake completo e forma de STRB nao testados', clk={37:'C',38:'C'}, rot=r68hc24, bus=lambda p: (), **CM)
# ------------------------------------------------------------ MCM68HC34
class M68HC34(M):
    DA = tuple(range(9,17)); DB = tuple(range(20,28)); AB = tuple(range(35,27,-1))
    ent = DA+DB+AB+(2,3,4,5,6,7,36,37,38,39,40); sai = DA+DB+(17,19); bi = DA+DB
    def zera(s): s.q = [None]*2048; s.a = [None]*2; s.en = [None]*2; s.fl = [None]*2; s.sem = [None]*6; s.dono = [None]*6
    def le(s, l, rs):
        a = s.a[l]
        if a is None: return None
        if not rs: return val(s.q[8*a:8*a+8])
        r = a & 7
        if r < 2: return None if s.en[l] is None else s.en[l] << 6 | s.fl[l] << 7
        return None if s.sem[r-2] is None else s.sem[r-2] << 7 | (s.dono[r-2] == l) << 6
    def passo(s, p):
        a = s.ant; r = {}
        if s.desce(p, 7): s.a[0] = by(a, s.DA)
        if p[36]: s.a[1] = by(p, s.AB)
        ant1 = by(a, s.AB) if a[36] else s.a[1]
        for l, E, cs, rs, rw, D_ in ((0,4,3,5,6,s.DA),(1,39,40,38,37,s.DB)):
            if s.desce(p, E) and not a[cs] and p[2]:
                ad = s.a[0] if l == 0 else ant1
                if ad is None: continue
                x = by(a, D_); k = ad & 7
                if not a[rs]:
                    if not a[rw]: s.q[8*ad:8*ad+8] = [a[i] for i in D_]
                elif k == 0 and not a[rw]: s.en[l] = None if x is None else x >> 6 & 1
                elif k == 1: s.fl[l if a[rw] else 1-l] = 0 if a[rw] else 1
                elif k > 1:
                    if a[rw]:
                        if s.sem[k-2] == 0: s.sem[k-2] = 1; s.dono[k-2] = l
                    elif s.sem[k-2] and s.dono[k-2] == l: s.sem[k-2] = 0
        if not p[2]: s.en = [0]*2; s.fl = [0]*2; s.sem = [1]*6; s.dono = [0,1,0,0,0,0]
        for l, E, cs, rs, rw, D_ in ((0,4,3,5,6,s.DA),(1,39,40,38,37,s.DB)):
            if p[E] and not p[cs]: r.update(sai8(D_, s.le(l, p[rs])) if p[rw] else dict.fromkeys(D_))
            else: r.update(dict.fromkeys(D_, 'Z'))
        for l, i in ((0,17),(1,19)): r[i] = None if s.en[l] is None or s.fl[l] is None else 'L' if s.en[l] and s.fl[l] else 'Z'
        return r
def r68hc34():
    m = M68HC34; WA, RA = mux(type('A', (), dict(D=m.DA)), 7, 4, 6)
    WB = lambda a, x, c='': [({37:0, **kv(m.AB, a), **kv(m.DB, x), 39:'C'}, c)]
    RB = lambda a, c='': [({**solta(m.DB), 37:1, **kv(m.AB, a)}, ''), ({39:1}, c), {39:0}]
    o = [({2:0,3:0,40:0,4:0,39:0,5:0,38:0,6:1,37:1,7:0,36:1,**solta(m.DA+m.DB)},'reset'),{2:1}]
    for a in range(256): o += WB(a, PAD(a), 'lado B grava a RAM' if a == 0 else '')
    o += [({**solta(m.DB),37:1,**kv(m.AB,0)},''),({39:1},'lado B le a RAM')]+[{**kv(m.AB, a), 39:'K'} for a in range(1,256)]+[{39:0}]
    for a in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += RA(a, 'lado A le o que B gravou')
    for a in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += WA(a, PAD(a) ^ 255, 'lado A grava')
    o += [({**solta(m.DA),6:1}, '')]
    for a in (0,255,1,2,4,8,16,32,64,128,0x55,0xAA): o += RB(a, 'lado B le o que A gravou')
    o += [({5:1,38:1}, 'registros: IRQ e semaforos')]
    for k in range(2,8): o += RA(k, f'semaforo {k-1} visto por A')+RB(k, 'e por B')
    o += WA(2, 0, 'A libera o semaforo 1')+[({**solta(m.DA),6:1}, '')]+RB(2, 'B encontra livre e toma')+RB(2, 'agora e de B')+RA(2)+WB(3, 0, 'B libera o semaforo 2')+[({**solta(m.DB),37:1}, '')]+RA(3, 'A encontra livre')+RA(3)+RB(3)
    o += WB(0, 0x40, 'liga a interrupcao de B')+[({**solta(m.DB),37:1}, '')]+WA(1, 0, 'A chama B')+[({**solta(m.DA),6:1}, '')]+RB(0, 'flag')+RB(1, 'ler o controle limpa')+RB(0)
    o += WA(0, 0x40, 'liga a interrupcao de A')+[({**solta(m.DA),6:1}, '')]+WB(1, 0, 'B chama A')+[({**solta(m.DB),37:1}, '')]+RA(0)+RA(1)+RA(0)
    return o+[({**solta(m.DA+m.DB),6:1,37:1}, ''),({3:1,40:1}, ''),({4:1,39:1}, '/CS altos: Z'),{4:0,39:0}]
Chip('MCM68HC34', 40, M68HC34, 18, (1,8), 'RAM de dupla porta 256x8, semaforos e interrupcoes', clk={7:'C',4:'C',39:'C'}, rot=r68hc34, bus=lambda p: (), **T)
def r68hc34c():
    m = M68HC34; o = [({2:0,3:1,40:0,4:0,39:0,5:0,38:0,6:1,37:1,7:0,36:1,**solta(m.DA+m.DB)},'reset'),{2:1}]
    o += [({37:0, **kv(m.AB, a), **kv(m.DB, PAD(a) ^ 255), 39:'C'}, 'grava o complemento' if a == 0 else '') for a in range(256)]
    return o+[({**solta(m.DB),37:1,**kv(m.AB,0)},''),({39:1},'le')]+[{**kv(m.AB, a), 39:'K'} for a in range(1,256)]+[{39:0}]
class M68HC34C(M68HC34): pass
Chip('MCM68HC34_COMPL', 40, M68HC34C, 18, (1,8), 'complemento do teste do MCM68HC34: RAM com o padrao invertido', clk={7:'C',4:'C',39:'C'}, rot=r68hc34c, bus=lambda p: (), **T)
# ============================================================ EXPERIMENTAIS: ciclo maximo de 10 us no datasheet
X = {**T, 'fam': 'MPUX'}
class M6850(B68):
    D = tuple(range(22,14,-1)); E, RW = 14, 13; ent = D+(2,3,4,8,9,10,11,13,14,23,24); sai = D+(5,6,7); bi = D
    def zera(s): s.c = None; s.mr = 0; s.td = None
    def sel(s, p): return p[8] and p[10] and not p[9]
    def reg(s, p): return p[11]
    def escreve(s, r, x):
        if r == 0:
            if x is None: s.c = None; return
            if x & 3 == 3: s.mr = 1; s.td = 1; s.c = None if s.c is None else s.c
            s.c = x
        else: s.td = None
    def le(s, r, p):
        if r or not s.mr or s.c is None or s.c & 3 == 3 or p[23]: return None
        t = None if s.td is None else int(s.td and not p[24])
        if t is None: return None
        i = t and s.c >> 5 & 3 == 1
        return t << 1 | p[24] << 3 | (0x80 if i else 0)
    def passo(s, p):
        s.ev(p); r = s.dados(p); ok = s.mr and s.c is not None and s.c & 3 != 3; m = s.c >> 5 & 3 if ok else None
        r[5] = None if not ok else b(m == 2); r[6] = None if not ok or s.td is None else b(m != 3)
        r[7] = None if not ok or s.td is None or p[23] else 'L' if m == 1 and not p[24] else 'Z'
        return r
def r6850():
    m = M6850; W, R_, ID = ciclo(m, (11,), 8, 0); o = [({8:1,10:1,9:0,13:1,14:0,2:1,3:0,4:0,23:0,24:0,**solta(m.D)},'')]+W(0,3,'master reset')+W(0,3)
    for x, t in ((0x15,'RTS baixo'),(0x55,'RTS alto'),(0x35,'IRQ de transmissao'),(0x75,'break: TxD baixo'),(0x15,'')): o += W(0, x, t)+R_(0, 'status')
    o += [({24:1}, 'CTS alto inibe TDRE')]+R_(0)+W(0,0x35)+R_(0)+[{24:0}]+R_(0)+W(0,0x15)
    for k, x in ((8,0),(10,0),(9,1)): o += [({13:1,**solta(m.D),k:x},''),({14:1},f'chip select do pino {k} desativa'),{14:0},{k:1-x}]
    return o
Chip('MC6850_X', 24, M6850, 1, 12, 'EXPERIMENTAL. ACIA: controle, status e modem; nao testa a serial', clk={14:'C'}, rot=r6850, bus=lambda p: (), **X)
class M6840(B68):
    D = tuple(range(25,17,-1)); E, RW = 17, 13; ent = D+(2,4,5,7,8,10,11,12,13,15,16,17,26,28); sai = D+(3,6,9,27); bi = D
    def zera(s): s.q = [None]*48; s.msb = s.lsb = None; s.c2 = None; s.r = 0
    def sel(s, p): return p[16] and not p[15] and p[8]
    def reg(s, p): return p[10]+2*p[11]+4*p[12]
    def escreve(s, r, x):
        if r == 0:
            if s.c2 == 1 and (x is None or not x & 1): s.r = 0
        elif r == 1: s.c2 = None if x is None else x & 1
        elif r & 1: k = 16*(r//2-1); s.q[k:k+16] = bitsde(x)+bitsde(s.msb)
        else: s.msb = x
    def le(s, r, p):
        if r == 0 or not s.r: return None
        if r == 1: return 0
        return s.lsb if r & 1 else val(s.q[16*(r//2-1)+8:16*(r//2-1)+16])
    def depois(s, r, p):
        if r and not r & 1: s.lsb = val(s.q[16*(r//2-1):16*(r//2-1)+8])
    def passo(s, p):
        s.ev(p)
        if not p[8]: s.q = [1]*48; s.c2 = 0; s.r = 1
        r = s.dados(p); r.update({3: 'L' if s.r else None, 6: 'L' if s.r else None, 27: 'L' if s.r else None, 9: 'Z' if s.r else None}); return r
def r6840():
    m = M6840; W, R_, ID = ciclo(m, (10,11,12), 16, 0); o = [({8:0,16:1,15:0,13:1,17:0,2:1,5:1,26:1,28:0,4:0,7:0,**solta(m.D)},'reset'),{17:'C'},{17:'C'},{8:1}]+R_(1,'status = 00')
    for t in (1,2,3): o += R_(2*t, f'contador {t} = FFFF')+R_(2*t+1)
    for x in (0x55AA,0xAA55,0x0F33,0xF0CC,0x0000):
        for t in (1,2,3): y = x ^ (0x1111*t if x else 0); o += W(2*t, y >> 8, f'latch {t} = {y:04X}')+W(2*t+1, y & 255)
        for t in (1,2,3): o += [({17:'C',16:0,**solta(m.D),13:1},'') if 0 else ({**solta(m.D),13:1},'')]+R_(2*t)+R_(2*t+1)
    for k, x in ((16,0),(15,1)): o += [({13:1,**solta(m.D),k:x},''),({17:1},f'chip select do pino {k} desativa'),{17:0},{k:1-x}]
    return o
Chip('MC6840_X', 28, M6840, 1, 14, 'EXPERIMENTAL. PTM: latches e leitura dos contadores em reset; nao testa a contagem', clk={17:'C'}, rot=r6840, bus=lambda p: (), **X)
class M6845(B68):
    D = tuple(range(33,25,-1)); E, RW = 23, 22; O = tuple(range(4,20))+(34,35,36,37,38,39,40); ent = D+(2,3,21,22,23,24,25); sai = D+O; bi = D
    def zera(s): s.q = [None]*14; s.a = None
    def sel(s, p): return not p[25]
    def reg(s, p): return p[24]
    def escreve(s, r, x):
        if not r: s.a = None if x is None else x & 31
        elif s.a == 14: s.q[8:14] = bitsde(x, 6)
        elif s.a == 15: s.q[0:8] = bitsde(x)
    def le(s, r, p):
        if not r: return None
        return val(s.q[8:14]) if s.a == 14 else val(s.q[0:8]) if s.a == 15 else None
    def passo(s, p): s.ev(p); r = s.dados(p); r.update(dict.fromkeys(s.O, 'L' if not p[2] and not p[3] and p.get(21) is not None and getattr(s, 'z', 0) else None)); s.z = not p[2] and (getattr(s, 'z', 0) or s.desce(p, 21)); return r
def r6845():
    m = M6845; W, R_, ID = ciclo(m, (24,), 25, 1); o = [({2:0,3:0,21:0,25:0,22:1,23:0,**solta(m.D)},'reset')]+[({21:'C'},'')]*3+[({2:1},'')]
    for x in (0,255,0x55,0xAA,0x33,0x0F,1,2,4,8,16,32,64,128):
        o += W(0,14)+W(1,x,f'cursor alto = {x & 63:02X}')+W(0,15)+W(1,x^255,'cursor baixo')+[({21:'C'},'mantem a memoria interna viva')]+W(0,14)+R_(1)+W(0,15)+R_(1)
    return o+[({22:1,**solta(m.D),25:1},''),({23:1},'/CS alto: Z'),{23:0},{25:0}]
for nm in ('MC6845_X','HD6845_X'): Chip(nm, 40, M6845, 1, 20, 'EXPERIMENTAL. CRTC: registro do cursor e saidas em reset; nao testa a varredura', clk={23:'C',21:'C'}, rot=r6845, bus=lambda p: (), **X)

class M6844(B68):
    D = tuple(range(28,20,-1)); A = (4,5,6,7,8); E, RW = 40, 3; ent = D+A+(2,3,29,30,31,32,38,39,40); sai = D+tuple(range(9,20))+(33,36,37); bi = D
    def zera(s): s.q = [None]*128; s.r = 0
    def sel(s, p): return not p[2]
    def reg(s, p): return num(p, s.A)
    def escreve(s, r, x):
        if r < 16: s.q[8*r:8*r+8] = bitsde(x)
    def le(s, r, p): return val(s.q[8*r:8*r+8]) if r < 16 else None
    def passo(s, p):
        s.ev(p)
        if not p[39] and s.desce(p, 40): s.r = 1
        r = s.dados(p); r.update(dict.fromkeys(s.sai[8:19], 'Z' if s.r else None)); r.update(dict.fromkeys((33,36,37), 'H' if s.r else None)); return r
def r6844():
    m = M6844; W, R_, ID = ciclo(m, m.A, 2, 1); o = [({39:0,2:0,3:1,40:0,38:0,29:0,30:0,31:0,32:0,**solta(m.D)},'reset')]+[{40:'C'}]*3+[{39:1}]
    for f, t in ((lambda a: PAD(a), 'enderecos e contagens'), (lambda a: PAD(a)^255, 'complemento')):
        for a in range(16): o += W(a, f(a), t if a == 0 else '')
        for a in range(16): o += R_(a)
    return o+[({3:1,**solta(m.D),2:1},''),({40:1},'/CS alto: Z'),{40:0},{2:0}]
Chip('MC6844_X', 40, M6844, 1, 20, 'EXPERIMENTAL. DMAC: registros de endereco e contagem; nao testa o DMA', clk={40:'C'}, rot=r6844, bus=lambda p: (), **X)
