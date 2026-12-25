"""Familia Z80 - Zilog Z80 Family Data Book (1989), conferido com o SGS Z80 Family Handbook (1990).
As versoes CMOS (Z84Cxx) aceitam clock parado; as NMOS (Z84xx) limitam cada fase do clock a 2 us: vao com sufixo _X."""
from tintel import *
ZC = dict(ttl=False, cmos=True, fam='Z80', so_rot=True, vmax=1000); ZX = {**ZC, 'fam':'Z80X'}
def dupla(cmos, nmos, n, mod, g, v, nota, clk, rot):
    if cmos: Chip(cmos, n, mod, g, v, nota, clk=clk, rot=rot, bus=nb, **ZC)
    if nmos: Chip(nmos, n, mod, g, v, 'EXPERIMENTAL (NMOS: fase do clock de no maximo 2 us). '+nota, clk=clk, rot=rot, bus=nb, **ZX)
# ------------------------------------------------------------ perifericos: barramento comum
class PZ(M):
    """W/R valem quando /IORQ sobe depois de 2 ou mais clocks; INTA e RETI pelo par /M1 + /IORQ ou /RD."""
    WRP = None                                       # so o DMA tem pino /WR
    M1R = False                                      # so o PIO: /M1 sozinho por 2 clocks = reset
    def zera(s): s.k = 0; s.ed = 0; s.m = None; s.niv = None; s.lim()
    def cru(s, p):
        s.k = s.k if hasattr(s, 'k') else 0; ck = s.desce(p, s.CK); a = s.ant
        # tipo do ciclo em curso
        io, rd, m1, ce = p[s.IORQ], p[s.RD], p[s.M1], p[s.CE]
        t = 'R' if not io and not rd and m1 and not ce else 'W' if not io and rd and m1 and not ce and not (s.WRP and p[s.WRP]) else 'A' if not io and not m1 and rd else 'F' if io and not m1 and not rd else 'S' if io and not m1 and rd else None
        if t != s.m:
            v = s.m; n = s.k; s.k = 0; s.m = t
            if v == 'W' and n >= 2: s.escreve(s.end(a), by(a, s.D), a)
            elif v == 'R' and n >= 2: s.lido(s.end(a), a)
            elif v == 'F' and n >= 1: s.busca(by(a, s.D), a)
            elif v == 'S' and n >= 2 and s.M1R and t is None: s.lim()
            elif v == 'A' and n >= 1: s.aceito(a)
            if t == 'A': s.congela(p)
        elif ck: s.k += 1
        return ck
    def busca(s, x, p):
        if s.ed == 1 and x == 0x4D and p[s.IEI]: s.reti()
        s.ed = int(x == 0xED)
    def end(s, p): return num(p, s.A)
    def lido(s, r, p): pass
    def congela(s, p): pass
    def aceito(s, p): pass
    def reti(s): pass
    def dados(s, p):
        r = dict.fromkeys(s.D, 'Z')
        if s.m == 'R': return sai8(s.D, None) if s.k < 2 else (lambda x: bt(s.D, x) if isinstance(x, list) else sai8(s.D, x))(s.le(s.end(p), p))
        if s.m == 'A' and p[s.IEI]:
            v = s.vetor(p)
            if v is not False: return sai8(s.D, None if s.k < 1 else v)
        return r
    def vetor(s, p): return False
def cz(m):
    C = {m.CK:'C'}; we = lambda x: {m.WRP:x} if m.WRP else {}
    W = lambda r, x, c='': [({**kv(m.A, r), **kv(m.D, x), m.CE:0, m.RD:1}, ''), {m.IORQ:0, **we(0), **C}, C, C, ({m.IORQ:1, **we(1), **C}, c)]
    R_ = lambda r, c='': [({**solta(m.D), **kv(m.A, r), m.CE:0, m.RD:0}, ''), {m.IORQ:0, **C}, C, (C, c), {m.IORQ:1, **C}]
    F = lambda x: [({**kv(m.D, x), m.CE:1, m.RD:0}, ''), {m.M1:0, **C}, C, {m.M1:1, **C}, {m.RD:1}, solta(m.D)]
    INTA = lambda c='': [({**solta(m.D), m.CE:1, m.RD:1}, ''), {m.M1:0, **C}, {m.IORQ:0, **C}, (C, c), {m.IORQ:1}, {m.M1:1, **C}, C]
    RETI = F(0xED)+F(0x4D)
    fora = lambda r: [({**solta(m.D), **kv(m.A, r), m.CE:1, m.RD:0}, ''), {m.IORQ:0, **C}, C, (C, '/CE alto: Z'), {m.IORQ:1, **C}]
    return W, R_, F, INTA, RETI, C, fora
# ------------------------------------------------------------ PIO
class MPIO(PZ):
    D = (19,20,1,40,39,38,3,2); PA = (15,14,13,12,10,9,8,7); PB = seq(27,34); CE, IORQ, RD, M1, CK, IEI = 4, 36, 35, 37, 25, 24; A = (6,5); M1R = True
    ent = D+PA+PB+(4,5,6,16,17,24,25,35,36,37); sai = D+PA+PB+(18,21,22,23); bi = D+PA+PB
    def lim(s): s.q = [None]*32; s.pt = [dict(m=None, w=None, v=None, ie=0, act=0, ic=None, mk=255, pd=0, sv=0, rdy=0, prx=None, ig=0) for _ in range(2)]     # q: saida A, saida B, dir A, dir B
    def zera(s):
        super().zera()
        for x in s.pt: x['m'] = 'x'                  # antes do reset: nada se sabe
    def escreve(s, r, x, p):
        n = r & 1; c = s.pt[n]
        if x is None: s.zera(); return
        if not r & 2:
            s.q[8*n:8*n+8] = bitsde(x)
            if c['m'] == 0: c['prx'] = 1
            return
        if c['w'] == 'dir': s.q[16+8*n:24+8*n] = bitsde(x); c['w'] = None
        elif c['w'] == 'mk': c['mk'] = x; c['w'] = None
        elif x & 15 == 15:
            c['m'] = x >> 6; c['rdy'] = 0; c['prx'] = None; c['w'] = 'dir' if x >> 6 == 3 else None
        elif x & 15 == 7:
            c['ic'] = x; c['ie'] = x >> 7; c['act'] = 0
            if x & 16: c['w'] = 'mk'; c['pd'] = 0
        elif x & 15 == 3: c['ie'] = x >> 7; c['act'] = 0
        elif not x & 1: c['v'] = x
    def lido(s, r, p):
        n = r & 1
        if not r & 2 and s.pt[n]['m'] == 1: s.pt[n]['prx'] = 1
    def le(s, r, p):
        n = r & 1; c = s.pt[n]; P = (s.PA, s.PB)[n]
        if r & 2: return None
        if c['m'] == 0: return s.q[8*n:8*n+8]
        if c['m'] == 1: return c.get('lt', [None]*8) if p[(16,17)[n]] else [p[i] for i in P]
        if c['m'] == 3: return [None if d is None else p[i] if d else q for i, d, q in zip(P, s.q[16+8*n:24+8*n], s.q[8*n:8*n+8])]
    def busca(s, x, p):
        super().busca(x, p)
        for c in s.pt: c['act'] = c['ie']
    def quem(s, p):
        for n, c in enumerate(s.pt):
            if c['sv']: return None
            if c['pd'] and c['act']: return n
    def congela(s, p): s.niv = s.quem(p)
    niv = None
    def vetor(s, p): return False if s.niv is None else s.pt[s.niv]['v']
    def aceito(s, p):
        if p[s.IEI] and s.niv is not None: s.pt[s.niv]['sv'] = 1; s.pt[s.niv]['pd'] = 0
        for c in s.pt: c['act'] = c['ie']
    def reti(s):
        for c in s.pt:
            if c['sv']: c['sv'] = 0; break
    def passo(s, p):
        s.pt = [dict(c) for c in s.pt]; ck = s.cru(p); r = {}
        for n, (P, st, rd) in enumerate(((s.PA,16,18),(s.PB,17,21))):
            c = s.pt[n]
            if c['m'] == 'x': r.update(dict.fromkeys(P)); r[rd] = None; continue
            if c['m'] in (0, 1):
                if ck and c['prx'] is not None: c['rdy'] = c['prx']; c['prx'] = None
                if s.sobe(p, st):
                    c['prx'] = 0; c['pd'] = 1 if c['ie'] else c['pd']
                    if c['m'] == 1: c['lt'] = [p[i] for i in P]
                r[rd] = None if c['prx'] is not None or not p[s.IORQ] else b(c['rdy'])
            else: r[rd] = 'L'
            if c['m'] == 0: r.update(dict.fromkeys(P) if not p[s.IORQ] else bt(P, s.q[8*n:8*n+8]))
            elif c['m'] == 3:
                for k, i in enumerate(P): d = s.q[16+8*n+k]; r[i] = None if d is None or not p[s.IORQ] else 'Z' if d else b(s.q[8*n+k])
                if c['ic'] is not None and c['w'] is None:
                    l = [(p[i] == (c['ic'] >> 5 & 1)) for k, i in enumerate(P) if not c['mk'] >> k & 1 and s.q[16+8*n+k]]
                    ig = int(bool(l) and (all(l) if c['ic'] & 64 else any(l)))
                    if ig and not c['ig'] and c['act']: c['pd'] = 1
                    c['ig'] = ig
            else: r.update(dict.fromkeys(P, 'Z' if c['m'] is None or c['m'] == 1 else None))
            if c['m'] is None: r[rd] = 'L'
        if any(c['m'] == 'x' for c in s.pt): r[22] = r[23] = None
        else:
            q = s.quem(p); sv = any(c['sv'] for c in s.pt); est = s.m in ('A','F','S') or s.ed
            r[23] = None if est else 'L' if q is not None and p[24] else 'Z'
            r[22] = 'L' if not p[24] else None if est else b(q is None and not sv)
        return {**s.dados(p), **r}
def rpio():
    m = MPIO; W, R_, F, INTA, RETI, C, fora = cz(m); TP = m.PA+m.PB; ck = [C]*3
    o = [({**solta(m.D+TP),4:1,36:1,35:1,37:1,16:1,17:1,24:1,25:0,5:0,6:0}, '')]+ck+[({37:0}, 'reset: /M1 sozinho por 3 clocks')]+ck+[{37:1}]+ck
    for n, P, st, nm in ((0,m.PA,16,'A'),(1,m.PB,17,'B')):
        o += W(2+n, 0x0F, f'porta {nm}: modo 0, saida')
        for x in AND1: o += W(n, x, f'porta {nm} = {x:02X}, RDY sobe')
        o += [C, ({st:0}, 'strobe'), {st:1}, C, (C, 'RDY desce')]+R_(n, 'le o que foi escrito')
        o += W(2+n, 0x4F, f'porta {nm}: modo 1, entrada')
        for x in (0x55, 0xAA): o += [(kv(P, x), ''), ({st:0}, 'strobe guarda o dado'), {st:1}, C, C, (kv(P, x ^ 255), 'muda o pino')]+R_(n, 'le o valor guardado')+ck
        o += [solta(P)]+W(2+n, 0xCF, f'porta {nm}: modo 3, bit a bit')+W(2+n, 0x0F, 'metade saida, metade entrada')+W(n, 0x5A)+[(kv(P[:4], 0xC), '')]+R_(n)+[solta(P)]
        o += W(2+n, 0xCF)+W(2+n, 0xF0)+W(n, 0xA5)+[(kv(P[4:], 0x3), '')]+R_(n)+[solta(P)]
    # interrupcoes em modo 3: OR, nivel alto
    for n, P, v, nm in ((0,m.PA,0x54,'A'),(1,m.PB,0xAA,'B')):
        o += W(2+n, 0xCF)+W(2+n, 0xFF, 'tudo entrada')+[(kv(P, 0), '')]+W(2+n, v, f'porta {nm}: vetor {v:02X}')+W(2+n, 0xB7, 'interrompe com qualquer bit em 1')+W(2+n, 0x00, 'todos os bits valem')+F(0)
        for k in (0, 7): o += [({P[k]:1}, f'bit {k} sobe: /INT e IEO baixos'), C, ({24:0}, 'IEI baixo'), ({24:1}, '')]+INTA('vetor')+[({P[k]:0}, 'em atendimento: IEO baixo')]+RETI+[(C, 'RETI libera IEO')]
        o += W(2+n, 0x03, 'interrupcao desligada')+[({P[3]:1}, 'nao interrompe'), {P[3]:0}, solta(P)]
    return o+fora(0)
dupla('Z84C20_PIO', 'Z8420_PIO_X', 40, MPIO, 11, 26, 'PIO: modos 0, 1 e 3, RDY/STB e interrupcoes; modo 2 nao testado', {25:'C'}, rpio)
# ------------------------------------------------------------ CTC
class MCTC(PZ):
    D = (25,26,27,28,1,2,3,4); CE, IORQ, RD, M1, CK, IEI = 16, 10, 6, 14, 15, 13; A = (18,19); T = (23,22,21,20); ZT = (7,8,9); ent = D+A+T+(6,10,13,14,15,16,17); sai = D+ZT+(11,12); bi = D
    def lim(s): s.q = [None]*32; s.c = [dict(cw=None, tc=0, ct=None, pd=0, sv=0, n=0, on=0, jun=0, z=0) for _ in range(4)]; s.v = None; s.ok = 0
    def cnt(s, n, *x):
        if x: s.q[8*n:8*n+8] = [None]*8 if x[0] is None else [x[0] >> k & 1 for k in range(8)]
        else: v = val(s.q[8*n:8*n+8]); return None if v is None else v or 256
    def escreve(s, n, x, p):
        c = s.c[n]
        if x is None: s.lim(); return
        if c['tc']:
            c['tc'] = 0; c['ct'] = x or 256; s.cnt(n, x); c['on'] = 1; c['n'] = 0
        elif x & 1:
            c['cw'] = x; c['tc'] = x >> 2 & 1
            if x & 2: c['on'] = 0
            if not x & 128: c['pd'] = 0
        elif n == 0: s.v = x & 0xF8
    def le(s, n, p):
        c = s.c[n]; return None if not c['on'] or not c['cw'] & 64 else s.cnt(n) & 255 if s.cnt(n) else None
    def quem(s):
        for n, c in enumerate(s.c):
            if c['sv']: return None
            if c['pd']: return n
    niv = None
    def congela(s, p): s.niv = s.quem()
    def vetor(s, p): return False if s.niv is None else None if s.v is None else s.v | s.niv << 1
    def aceito(s, p):
        if p[s.IEI] and s.niv is not None: s.c[s.niv]['sv'] = 1; s.c[s.niv]['pd'] = 0
    def reti(s):
        for c in s.c:
            if c['sv']: c['sv'] = 0; break
    def passo(s, p):
        s.c = [dict(c) for c in s.c]; ck = s.cru(p); r = {}; duv = 0
        if not p[17]: s.lim(); s.ok = 1; s.m = None; s.k = s.ed = 0; s.niv = None
        for n, c in enumerate(s.c):
            if ck and c['z']: c['z'] -= 1
            if c['on'] and c['cw'] & 64:
                a, z = s.ant[s.T[n]], p[s.T[n]]
                if a != z and z == c['cw'] >> 4 & 1: c['jun'] = 3
                if ck and c['jun']:
                    c['jun'] -= 1
                    if not c['jun']:
                        v = s.cnt(n)
                        if v is not None:
                            v -= 1; c['z'] = 4 if v == 0 else c['z']; s.cnt(n, (v or c['ct']) & 255)
                            if v == 0 and c['cw'] & 128: c['pd'] = 1
            elif c['on'] and ck:
                c['n'] += 1; alvo = c['ct']*(256 if c['cw'] & 32 else 16); c['w'] = alvo - 8 <= c['n'] < alvo + 8
                if c['n'] == alvo + 8 and c['cw'] & 128: c['pd'] = 1
            t = c['on'] and not c['cw'] & 64
            duv |= bool((t and c.get('w')) or c['jun'])
            if n < 3: r[s.ZT[n]] = None if not s.ok or c['z'] or c['jun'] or (t and (c.get('w') or c['n'] > c['ct']*16 - 8)) else 'L'
        if not s.ok: r[11] = r[12] = None
        else:
            q = s.quem(); sv = any(c['sv'] for c in s.c); est = s.m in ('A','F') or s.ed or duv
            r[12] = None if est else 'L' if q is not None and p[13] else 'Z'
            r[11] = 'L' if not p[13] else None if est else b(q is None and not sv)
        return {**s.dados(p), **r}
def rctc():
    m = MCTC; W, R_, F, INTA, RETI, C, fora = cz(m); o = [({**solta(m.D),16:1,10:1,6:1,14:1,13:1,15:0,17:0,18:0,19:0,**{i:0 for i in m.T}}, 'reset')]+[C]*4+[{17:1}, C, C]
    pul = lambda n, a=1: [({m.T[n]:a}, ''), C, C, C, {m.T[n]:1-a}, C]
    for n in range(4):
        for x in (0x55, 0xAA): o += W(n, 0x57, f'canal {n}: contador, borda de subida')+W(n, x, f'constante {x:02X}')+R_(n, 'le a contagem')+pul(n)+R_(n, 'desceu 1')
        o += W(n, 0x57)+W(n, 0x81)+pul(n)+R_(n)+pul(n)+R_(n)
        o += [({m.T[n]:1}, '')]+W(n, 0x47, 'borda de descida')+W(n, 0x10)+pul(n, 0)+R_(n)+[({m.T[n]:0}, '')]+W(n, 0x03, 'para o canal')
    o += W(0, 0xA8, 'vetor A8')
    for n in range(4): o += W(n, 0xD7, f'canal {n}: contador com interrupcao')+W(n, 2)+pul(n)+pul(n)+[C, C, (C, 'chegou a zero: /INT e IEO baixos')]+R_(n, 'recarregou')+INTA('vetor do canal')+RETI+[(C, 'RETI libera IEO')]
    o += W(0, 0x50)+pul(3)+pul(3)+[C, C]+pul(1)+pul(1)+[C, C, (C, 'canais 1 e 3 pedem juntos')]+INTA('o canal 1 vem antes')+RETI+INTA('depois o 3')+RETI+[C]
    for n in range(4): o += W(n, 0x03)
    o += W(2, 0x87, 'canal 2: timer, prescaler 16')+W(2, 2)+[({**solta(m.D)}, '')]+[C]*20+[(C, 'ainda contando')]+[C]*24+[(C, 'terminou')]+INTA('vetor do canal 2')+W(2, 0x03)+RETI
    o += W(1, 0xA7, 'canal 1: prescaler 256')+W(1, 1)+[C]*40+[(C, 'nao pode ter terminado')]+W(1, 0x03)
    return o+fora(0)+[({17:0}, 'reset'), C, C, C, {17:1}]
dupla('Z84C30_CTC', 'Z8430_CTC_X', 28, MCTC, 5, 24, 'CTC: contador, timer e interrupcoes nos 4 canais; o pulso alto de ZC/TO nao e conferido', {15:'C'}, rctc)
# ------------------------------------------------------------ SIO/0, SIO/1, SIO/2 e DART
def fsio(tipo):
    B = {'0': dict(dcd=22,cts=23,rts=24,dtr=25,txd=26,rxc=27,txc=27,rxd=28,syn=29), '1': dict(dcd=22,cts=23,rts=24,dtr=None,txd=25,rxc=27,txc=26,rxd=28,syn=29), '2': dict(dcd=22,cts=23,rts=24,dtr=25,txd=26,rxc=28,txc=27,rxd=29,syn=None)}[tipo]
    CA = dict(dcd=19,cts=18,rts=17,dtr=16,txd=15,rxc=13,txc=14,rxd=12,syn=11,wr=10); CB = {**B, 'wr':30}
    e2 = tuple(sorted({c[k] for c in (CA, CB) for k in ('dcd','cts','rxc','txc','rxd','syn') if c[k]}))
    class X(PZ):
        D = (40,1,39,2,38,3,37,4); CE, IORQ, RD, M1, CK, IEI = 35, 36, 32, 8, 20, 6; A = (34,33); CH = (CA, CB); ent = D+A+e2+(6,8,20,21,32,35,36); sai = D+(5,7)+tuple(c[k] for c in (CA, CB) for k in ('rts','dtr','txd','wr') if c[k]); bi = D
        def lim(s): s.c = [s.novo() for _ in range(2)]; s.ok = 0; s.v = None
        def novo(s): return dict(p=0, w={i: 0 for i in range(8)}, rx=None, buf=[], es=99, sv=0, t=0, w4=0)
        def escreve(s, r, x, p):
            n = r & 1; c = s.c[n]
            if x is None: s.lim(); return
            if not r & 2: c['es'] = 0; c['txs'] = 1; return
            k = c['p']; c['p'] = 0; c['t'] = 0
            if k == 0:
                c['p'] = x & 7; cmd = x >> 3 & 7
                if cmd == 3: s.c[n] = s.novo()
                elif cmd == 2: c['es'] = 0
            else:
                c['w'][k] = x
                if k == 2 and n == 1: s.v = x
                if k == 3 and not x & 1: c['rx'] = None
        def lido(s, r, p):
            c = s.c[r & 1]
            if r & 2: c['p'] = 0
            elif c['buf']: c['buf'] = c['buf'][1:]
        def quem(s):
            for n, c in enumerate(s.c):
                if c['sv']: return None
                if c['buf'] and c['w'][1] >> 3 & 3 in (2, 3): return n
        niv = None
        def congela(s, p): s.niv = s.quem()
        def vetor(s, p):
            if s.niv is None: return False
            if s.v is None: return None
            return (s.v & 0xF1 | (6 if s.niv == 0 else 2) << 1) if s.c[1]['w'][1] & 4 else s.v
        def aceito(s, p):
            if p[s.IEI] and s.niv is not None: s.c[s.niv]['sv'] = 1
        def reti(s):
            for c in s.c:
                if c['sv']: c['sv'] = 0; break
        def le(s, r, p):
            n = r & 1; c = s.c[n]; h = s.CH[n]
            if not r & 2: return c['buf'][0] if c['buf'] else None
            if c['p'] == 0:
                if c['es'] < 6 or c.get('txs'): return None
                pend = None if n else int(any(x['buf'] and x['w'][1] >> 3 & 3 for x in s.c))
                return [int(bool(c['buf'])), pend if n == 0 else 0, 1, 1-p[h['dcd']], 1-p[h['syn']] if h['syn'] else None, 1-p[h['cts']], None, None]
            if c['p'] == 1: return [None if c.get('txs') else 1, None, None, None, 0, 0, 0, 0]
            if c['p'] == 2 and n == 1: return None if s.v is None or c['w'][1] & 4 else s.v
        def passo(s, p):
            s.c = [{**c, 'w': dict(c['w'])} for c in s.c]; ck = s.cru(p); r = {}
            if not p[21]: s.lim(); s.ok = 1; s.m = None; s.k = s.ed = 0; s.niv = None
            for n, c in enumerate(s.c):
                h = s.CH[n]
                if p[21] and any(s.ant[h[k]] != p[h[k]] for k in ('dcd','cts','syn') if h[k]): c['es'] = -99
                if ck and p[21]: c['es'] = min(99, c['es']+1) if c['es'] >= 0 else c['es']; c['t'] += 1
                if s.sobe(p, h['rxc']) and c['w'][3] & 1 and c['w'][4] >> 6 == 0 and c['w'][3] >> 6 == 3:
                    d = p[h['rxd']]
                    if c.get('nov'): c['nov'] = [c['nov'][0], c['nov'][1]-1]
                    if c['rx'] is None: c['rx'] = [] if not d else None
                    elif len(c['rx']) < 8: c['rx'] = c['rx']+[d]
                    else: c['nov'] = [val(c['rx']), 3]; c['rx'] = None
                if c.get('nov') and c['nov'][1] <= 0 and ck: c['buf'] = c['buf']+[c['nov'][0]]; c['nov'] = None
                w5 = c['w'][5]; ok = s.ok and c['t'] >= 4 and p[s.IORQ]; tx = not c.get('txs')
                r[h['rts']] = b(not w5 & 2) if ok and tx else None; r[h['txd']] = b(not (w5 & 16)) if ok and tx else None
                if h['dtr']: r[h['dtr']] = b(not w5 & 128) if ok else None
                w1 = c['w'][1]; r[h['wr']] = None if not ok or c.get('nov') else 'Z' if not w1 & 0xC0 else b(not c['buf']) if w1 & 0xE0 == 0xE0 else None
            if not s.ok: r[5] = r[7] = None
            else:
                q = s.quem(); sv = any(c['sv'] for c in s.c); est = s.m in ('A','F') or s.ed or any(c.get('nov') for c in s.c) or not p[s.IORQ]
                r[5] = None if est else 'L' if q is not None and p[6] else 'Z'
                r[7] = 'L' if not p[6] else None if est else b(q is None and not sv)
            return {**s.dados(p), **r}
    def rot():
        W, R_, F, INTA, RETI, C, fora = cz(X); ck = [C]*7
        o = [({**solta(X.D),35:1,36:1,32:1,8:1,6:1,20:0,21:0,34:0,33:0,**{i:1 for i in e2},**{c['rxc']:0 for c in X.CH},**{c['txc']:0 for c in X.CH}}, 'reset')]+[C]*4+[{21:1}]+[C]*5
        def reg(n, k, x, c=''): return W(2+n, k)+W(2+n, x, c)
        for n, h in enumerate(X.CH):
            nm = 'AB'[n]; o += W(2+n, 0x18, f'canal {nm}: reset do canal')+ck+reg(n, 4, 0x04, '1x, 1 stop, sem paridade')
            for x, t in ((0x02,'RTS baixo'),(0x80,'DTR baixo'),(0x82,'os dois'),(0x10,'break: TxD baixo'),(0x00,'')): o += reg(n, 5, x, t)+[C]*4
            for k, nk in (('dcd','DCD'),('cts','CTS'),('syn','SYNC/RI')):
                if h[k]: o += [({h[k]:0}, f'/{nk}{nm} baixo')]+W(2+n, 0x10)+W(2+n, 0x10)+ck+R_(2+n, 'RR0')+[{h[k]:1}]
            o += W(2+n, 0x10)+W(2+n, 0x10)+ck+R_(2+n, 'RR0 em repouso')+W(2+n, 1)+R_(2+n, 'RR1: tudo enviado, sem erros')
        for x in (0x55, 0xAA, 0x40): o += reg(1, 2, x, f'vetor = {x:02X}')+W(3, 2)+R_(3, 'RR2')
        o += reg(1, 1, 0x04, 'o estado modifica o vetor')
        for n, h, ds in ((0, X.CH[0], (0x55,0x0F)), (1, X.CH[1], (0xAA,0xC3))):
            nm = 'AB'[n]; o += reg(n, 1, 0xF0 | (4 if n else 0), f'canal {nm}: interrompe na recepcao, /READY')+reg(n, 3, 0xC1, 'liga o receptor, 8 bits')+ck
            for x in ds:
                bits = [0]+[x >> k & 1 for k in range(8)]+[1]*5
                for j, d in enumerate(bits): o += [({h['rxd']:d, **C}, f'{nm} recebe {x:02X}' if j == 0 else ''), {h['rxc']:'C'}, C, C]
                o += [C, C, (C, 'chegou: /INT e /READY baixos')]+INTA('vetor')+R_(n, 'le o caractere')+RETI+[C, (C, 'tudo solto')]
        return o+fora(2)+[({21:0}, 'reset')]+[C]*4+[{21:1}]
    return X, rot
for t in '012': X, r = fsio(t); dupla(f'Z84C4{t}_SIO{t}', f'Z844{t}_SIO{t}_X', 40, X, 31, 9, f'SIO/{t}: registros, modem, recepcao assincrona e interrupcoes; a transmissao so em break', {20:'C'}, r)
X, r = fsio('0'); dupla(None, 'Z8470_DART_X', 40, X, 31, 9, 'DART: registros, modem, recepcao e interrupcoes; a transmissao so em break', {20:'C'}, r)
# ------------------------------------------------------------ DMA
class MDMA(PZ):
    D = (35,34,33,32,31,29,28,27); AD = (6,5,4,3,2,1,40,39,24,23,22,21,20,19,18,17); CE, IORQ, RD, M1, CK, IEI = 16, 10, 9, 26, 7, 38; A = (); WR, MREQ = 8, 12; WRP = 8
    ent = D+(7,8,9,10,14,16,25,26,38); sai = D+AD+(8,9,10,12,13,15,36,37); bi = D+(8,9,10)
    def lim(s): s.r = dict(As=[None]*2, Bs=[None]*2, ln=[None]*2); s.fila = []; s.A_ = s.B_ = s.bc = None; s.mask = 127; s.lista = []; s.on = 0; s.f = 0; s.n = 0; s.dado = None; s.rst = 0; s.st = None
    def escreve(s, r, x, p):
        if x is None: s.lim(); return
        if s.f: return
        s.on = 0
        if s.fila:
            k, i = s.fila[0]; s.fila = s.fila[1:]
            if k == 'mask': s.mask = x
            elif k in s.r: s.r = {**s.r, k: [x if j == i else v for j, v in enumerate(s.r[k])]}
            return
        if not x & 128:
            if x & 3: s.fila = [q for b_, q in ((8,('As',0)),(16,('As',1)),(32,('ln',0)),(64,('ln',1))) if x & b_]
            elif x & 64: s.fila = [('tm',0)]
        elif x & 3 == 1: s.fila = [q for b_, q in ((4,('Bs',0)),(8,('Bs',1))) if x & b_]
        elif x & 7 == 2: s.w5 = x
        elif x & 3 == 3:
            if x == 0xC3: s.rst = min(6, s.rst+1); s.mask = 127; s.lista = []; s.st = None
            elif x == 0xCF: s.A_ = val16(s.r['As']); s.B_ = val16(s.r['Bs']); s.bc = 0; s.st = 0x38
            elif x == 0xBB: s.fila = [('mask',0)]
            elif x == 0xA7: s.lista = [k for k in range(7) if s.mask >> k & 1]
            elif x == 0x87: s.on = 1; s.n = 0
    w5 = 0
    def le(s, r, p):
        if not s.lista: return None
        k = s.lista[0]
        if k == 0: return [None]*3+[1, None if s.st is None else 1, None, None, None] if s.st == 0x38 else [None]*8
        v = {1: 0 if s.bc == 0 else None, 2: 0 if s.bc == 0 else None, 3: s.A_ and s.A_ & 255, 4: s.A_ and s.A_ >> 8, 5: s.B_ and s.B_ & 255, 6: s.B_ and s.B_ >> 8}[k]
        return v
    def lido(s, r, p): s.lista = s.lista[1:]
    def passo(s, p):
        r = {13: None, 15: None, 36: None, 37: None}
        dono = s.f > 1
        if not dono:
            q = dict(p)
            for i in (8, 9, 10):
                if q[i] is None: q[i] = 1
            sv = s.ant; s.ant = {k: (1 if v is None and k in (8,9,10) else v) for k, v in s.ant.items()}; ck = s.cru(q); s.ant = sv
        else: ck = s.desce(p, 7); q = p
        ok = s.rst >= 6; pronto = s.on and p[25] and s.w5 & 0x18 == 0x18 and s.A_ is not None and s.B_ is not None
        if ck:
            if s.f == 0 and pronto: s.n += 1; s.f = 1 if s.n >= 4 else 0; s.n = 0 if s.f else s.n
            elif s.f == 1: s.n = s.n+1 if not p[14] else 0
            elif s.f in (3, 5): s.n += 1
            if s.f == 1 and s.n >= 7 and not p[16]: s.f = 2                       # parado na leitura
            elif s.f == 1 and s.n >= 4 and p[16]: s.f = 9
            elif s.f == 2 and p[16]: s.f = 3; s.n = 1
            elif s.f == 3 and s.n == 2: s.dado = by(p, s.D)
            elif s.f == 3 and s.n >= 7 and not p[16]: s.f = 4                     # parado na escrita
            elif s.f == 3 and s.n > 2 and p[16]: s.f = 9
            elif s.f == 4 and p[16]: s.f = 5; s.n = 1
            elif s.f == 5 and s.n >= 30: s.f = 6; s.on = 0; s.st = None; s.A_ = s.B_ = s.bc = None
        if s.f == 6 and p[14]: s.f = 0; s.n = 0; s.m = None; s.k = 0
        r.update(dict.fromkeys(s.D+s.AD+(8,9,10,12)))
        if ok:
            r[36] = b(p[38]) if s.m not in ('A','F') else None; r[37] = 'Z'
            r[15] = {0: None if pronto else 'Z', 1:'L', 2:'L', 3:'L', 4:'L', 5:None, 6:'Z', 9:None}[s.f]
            r[13] = 'H' if p[14] else 'H' if s.f in (1,2,3,4) else None if s.f or pronto else 'L'
        if s.f in (0, 6) and ok:
            r.update(dict.fromkeys(s.AD+(12,), 'Z')); r.update({i: 'Z' for i in (8,9,10)}); r.update(s.dados(q) if s.f == 0 else {})
        elif s.f == 1: pass
        elif s.f == 2: r.update(bits(s.A_, s.AD)); r.update({8:'H',9:'L',10:'H',12:'L'})
        elif s.f == 4: r.update(bits(s.B_, s.AD)); r.update({8:'L',9:'H',10:'H',12:'L'}); r.update(sai8(s.D, s.dado))
        return r
def val16(l): return None if None in l else l[0] | l[1] << 8
def rdma():
    m = MDMA; W0, R0, F, INTA, RETI, C, fora = cz(m); W = lambda x, c='': W0(0, x, c)
    o = [({**solta(m.D),16:1,10:1,9:1,8:1,26:1,14:1,25:0,38:1,7:0}, '')]+[C]*3
    for k in range(6): o += W(0xC3, 'reset (6 vezes, como manda o manual)' if k == 0 else '')
    o += [({38:0}, 'IEO acompanha IEI'), {38:1}, ({14:0}, '/BAO acompanha /BAI'), {14:1}]
    def prog(a, d, n): 
        return [y for x in (0x7D, a & 255, a >> 8, n & 255, n >> 8, 0x14, 0x10, 0xAD, d & 255, d >> 8, 0x9A) for y in W(x)]+W(0xCF, f'LOAD: A = {a:04X}, B = {d:04X}')
    for a, d in ((0x5555,0xAAAA),(0xAA55,0x0FF0)):
        o += prog(a, d, 1)+W(0xBB)+W(0x7E, 'mascara de leitura')+W(0xA7, 'inicia a leitura')
        for k in range(6): o += R0(0, ('contador de bytes','','endereco A','','endereco B','')[k])
    for a, d, x in ((0x5555,0xAAAA,0x5A),(0xAAAA,0x5555,0xA5),(0x00FF,0xFF00,0x0F),(0xF0F0,0x0F0F,0xF1)):
        o += prog(a, d, 1)+W(0x87, 'habilita')+[({**solta(m.D),16:1,8:'.',9:1,10:1}, '')]
        o += [({25:1}, 'RDY')]+[C]*5+[(C, '/BUSREQ baixo'), ({9:'.',10:'.'}, ''), ({16:0}, '/WAIT congela a transferencia'), ({14:0}, 'o DMA assume o barramento')]+[C]*8+[(C, f'le do endereco {a:04X}')]
        o += [({**kv(m.D, x), 16:1, **C}, f'dado = {x:02X}'), {16:0, **C}, solta(m.D)]+[C]*5+[(C, f'grava {x:02X} em {d:04X}')]
        o += [({16:1}, 'solta: termina o bloco'), {25:0}]+[C]*31+[({14:1}, 'devolve o barramento'), {8:1,9:1,10:1}, C, C]
    return o
dupla('Z84C10_DMA', 'Z8410_DMA_X', 40, MDMA, 30, 11, 'DMA: registros, enderecos e transferencia de memoria para memoria; busca e interrupcoes nao testadas', {7:'C'}, rdma)
