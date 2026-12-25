"""CPU Z84C00: /WAIT em baixo congela a CPU no meio de cada ciclo; confere-se o barramento parado."""
from tz80 import *
class Falta(Exception): pass
class Perdido(Exception): pass
PAR = [1 - bin(x).count('1') % 2 for x in range(256)]
def exe(r, ack, ev=None):
    """Executa UMA instrucao a partir dos dados ja vistos (ack). Levanta Falta(ciclo) quando precisa de outro ciclo de barramento."""
    it = iter(ack)
    def ciclo(*c):
        try: return next(it)
        except StopIteration: raise Falta(c)
    def F():
        v = ciclo('F', r['PC']); r['PC'] = r['PC']+1 & 0xFFFF; return v
    def rd(a): return ciclo('R', a & 0xFFFF)
    def wr(a, v, m=255): ciclo('W', a & 0xFFFF, v & 255, m)
    def imm(): v = rd(r['PC']); r['PC'] = r['PC']+1 & 0xFFFF; return v
    def imm16(): l = imm(); return l | imm() << 8
    g = lambda k: r[k]
    def g16(k): return r['SP'] if k == 'SP' else r[k[0]] << 8 | r[k[1]] if k[0] != 'I' else r[k]
    def s16(k, v):
        v &= 0xFFFF
        if k == 'SP' or k[0] == 'I': r[k] = v
        else: r[k[0]], r[k[1]] = v >> 8, v & 255
    def push(v, m=255): r['SP'] = r['SP']-1 & 0xFFFF; wr(r['SP'], v >> 8); r['SP'] = r['SP']-1 & 0xFFFF; wr(r['SP'], v & 255, m)
    def pop(): l = rd(r['SP']); r['SP'] = r['SP']+1 & 0xFFFF; h = rd(r['SP']); r['SP'] = r['SP']+1 & 0xFFFF; return l | h << 8
    # flags: S80 Z40 H10 P04 N02 C01 (bits 3 e 5 ignorados)
    def alu(k, v):
        a, c = r['A'], (r['F'] & 1 if k in (1, 3) else 0)
        if k in (0, 1):
            c = c if k == 1 else 0; t = a+v+c; f = (t > 255) | (((a & 15)+(v & 15)+c) > 15) << 4 | ((~(a ^ v) & (a ^ t)) >> 7 & 1) << 2; t &= 255; r['A'] = t
        elif k in (2, 3, 7):
            c = c if k == 3 else 0; t = a-v-c; f = 2 | (t < 0) | (((a & 15)-(v & 15)-c) < 0) << 4 | (((a ^ v) & (a ^ t)) >> 7 & 1) << 2; t &= 255
            if k != 7: r['A'] = t
        else:
            t = a & v if k == 4 else a ^ v if k == 5 else a | v; f = PAR[t] << 2 | (16 if k == 4 else 0); r['A'] = t
        r['F'] = f | t & 128 | (64 if t == 0 else 0)
    def inc(v, d):
        t = v+d & 255; r['F'] = r['F'] & 1 | t & 128 | (64 if not t else 0) | (0 if d > 0 else 2) | ((v & 15 == 15) if d > 0 else (v & 15 == 0)) << 4 | ((v == 127) if d > 0 else (v == 128)) << 2; return t
    def rot(k, v):
        c = r['F'] & 1
        if k == 0: n = v >> 7; t = v << 1 | n
        elif k == 1: n = v & 1; t = v >> 1 | n << 7
        elif k == 2: n = v >> 7; t = v << 1 | c
        elif k == 3: n = v & 1; t = v >> 1 | c << 7
        elif k == 4: n = v >> 7; t = v << 1
        elif k == 5: n = v & 1; t = v >> 1 | v & 128
        elif k == 7: n = v & 1; t = v >> 1
        else: raise Perdido
        return t & 255, n
    R8 = ('B','C','D','E','H','L',None,'A'); ix = None
    def ea():
        if ix is None: return g16('HL')
        d = imm(); return r[ix]+(d-256 if d > 127 else d)
    def le8(k):
        if k == 6: return rd(ea())
        return r[R8[k]]
    def es8(k, v):
        if k == 6: wr(ea(), v)
        else: r[R8[k]] = v
    cond = lambda k: [not r['F'] & 64, r['F'] & 64, not r['F'] & 1, r['F'] & 1, not r['F'] & 4, r['F'] & 4, not r['F'] & 128, r['F'] & 128][k]
    if ev:
        r['halt'] = 0; r['iff'] = 0
        if ev == 'n': ciclo('F', r['PC']); push(r['PC']); r['PC'] = 0x66; return 3
        v = ciclo('A', r['PC']); push(r['PC'])
        if r['im'] == 1: r['PC'] = 0x38
        elif r['im'] == 2: a = r['I'] << 8 | v; l = rd(a); r['PC'] = l | rd(a+1) << 8
        else: raise Perdido
        return 3
    r['ei'] = 0
    if r['halt']: ciclo('F', r['PC']); return 0
    op = F()
    if op in (0xDD, 0xFD): ix = 'IX' if op == 0xDD else 'IY'; op = F()
    hl = ix or 'HL'
    RP = ('BC','DE',hl,'SP'); x, y, z = op >> 6, op >> 3 & 7, op & 7
    if ix and not (op in (0x21,0x36,0xE5,0xE1,0x23,0x2B,0xE9,0xF9,0x09,0x19,0x29,0x39,0x22,0x2A,0xE3) or (x == 1 and (y == 6) != (z == 6)) or (x == 2 and z == 6)): raise Perdido
    if op == 0: return 0
    if x == 1:
        if op == 0x76: r['halt'] = 1; return 0
        if y == 6: wr(ea(), r[R8[z]]); return 5
        r[R8[y]] = le8(z); return 5 if ix else 0
    if op == 0xAF and r['A'] is None: r['A'] = 0                   # XOR A zera, valha o que valer
    if x == 2: alu(y, le8(z)); return 5 if ix else 0
    if x == 0:
        if z == 1 and not y & 1: s16(RP[y >> 1], imm16()); return 0
        if z == 1:
            a, v = g16(hl), g16(RP[y >> 1]); t = a+v; r['F'] = r['F'] & 0xC4 | t >> 16 | (((a & 0xFFF)+(v & 0xFFF)) >> 12) << 4; s16(hl, t); return 7
        if z == 2:
            if y == 0: wr(g16('BC'), r['A'])
            elif y == 1: r['A'] = rd(g16('BC'))
            elif y == 2: wr(g16('DE'), r['A'])
            elif y == 3: r['A'] = rd(g16('DE'))
            elif y == 4: a = imm16(); v = g16(hl); wr(a, v & 255); wr(a+1, v >> 8)
            elif y == 5: a = imm16(); l = rd(a); s16(hl, l | rd(a+1) << 8)
            elif y == 6: wr(imm16(), r['A'])
            else: r['A'] = rd(imm16())
            return 0
        if z == 3: s16(RP[y >> 1], g16(RP[y >> 1])+(-1 if y & 1 else 1)); return 2
        if z in (4, 5):
            if y == 6: a = ea(); wr(a, inc(rd(a), 1 if z == 4 else -1)); return 1
            r[R8[y]] = inc(r[R8[y]], 1 if z == 4 else -1); return 0
        if z == 6:
            if y == 6: a = ea(); wr(a, imm()); return 2
            r[R8[y]] = imm(); return 0
        if z == 0:
            if y == 1: r['A'], r['A_'], r['F'], r['F_'] = r['A_'], r['A'], r['F_'], r['F']; return 0
            if y == 2: r['B'] = r['B']-1 & 255; d = imm(); r['PC'] = r['PC']+((d ^ 128)-128 if r['B'] else 0) & 0xFFFF; return 6
            d = imm()
            if y == 3 or cond(y-4): r['PC'] = r['PC']+(d ^ 128)-128 & 0xFFFF
            return 5
        a = r['A']
        if y < 4: t, n = rot(y, a); r['A'] = t; r['F'] = r['F'] & 0xC4 | n
        elif y == 4:
            f = r['F']; d = (6 if f & 16 or a & 15 > 9 else 0) | (0x60 if f & 1 or a > 0x99 else 0); t = a-d & 255 if f & 2 else a+d & 255
            r['F'] = f & 2 | (f & 1 or a > 0x99) | ((a ^ t) & 16) | t & 128 | (64 if not t else 0) | PAR[t] << 2; r['A'] = t
        elif y == 5: r['A'] = a ^ 255; r['F'] |= 0x12
        elif y == 6: r['F'] = r['F'] & 0xC4 | 1
        else: r['F'] = r['F'] & 0xC4 | (r['F'] & 1) << 4 | (r['F'] & 1) ^ 1
        return 0
    if op == 0xCB:
        op = F(); x, y, z = op >> 6, op >> 3 & 7, op & 7
        v = rd(g16('HL')) if z == 6 else r[R8[z]]
        if x == 1: r['F'] = r['F'] & 1 | 16 | (0 if v >> y & 1 else 0x44) | (128 if y == 7 and v & 128 else 0); return 1
        if x == 0: v, n = rot(y, v); r['F'] = n | v & 128 | (64 if not v else 0) | PAR[v] << 2
        else: v = v & ~(1 << y) if x == 2 else v | 1 << y
        if z == 6: wr(g16('HL'), v)
        else: r[R8[z]] = v
        return 1
    if op == 0xED:
        op = F(); y, z = op >> 3 & 7, op & 7
        if op == 0x44: v = r['A']; r['A'] = 0; alu(2, v); return 0
        if op == 0x47: r['I'] = r['A']; return 1
        if op == 0x57: r['A'] = r['I']; r['F'] = r['F'] & 1 | r['A'] & 128 | (64 if not r['A'] else 0) | r['iff'] << 2; return 1
        if op in (0x46, 0x56, 0x5E): r['im'] = {0x46:0,0x56:1,0x5E:2}[op]; return 0
        if op in (0x4D, 0x45): r['PC'] = pop(); return 0
        if op >> 6 == 1 and z == 0 and y != 6: v = ciclo('I', g16('BC')); r[R8[y]] = v; r['F'] = r['F'] & 1 | v & 128 | (64 if not v else 0) | PAR[v] << 2; return 0
        if op >> 6 == 1 and z == 1 and y != 6: ciclo('O', g16('BC'), r[R8[y]], 255); return 0
        if op >> 6 == 1 and z == 3:
            k = ('BC','DE','HL','SP')[y >> 1]; a = imm16()
            if y & 1: l = rd(a); s16(k, l | rd(a+1) << 8)
            else: v = g16(k); wr(a, v & 255); wr(a+1, v >> 8)
            return 0
        if op >> 6 == 1 and z == 2:
            a, v, c = g16('HL'), g16(('BC','DE','HL','SP')[y >> 1]), r['F'] & 1
            if y & 1: t = a+v+c; f = (t > 0xFFFF) | (((a & 0xFFF)+(v & 0xFFF)+c) > 0xFFF) << 4 | ((~(a ^ v) & (a ^ t)) >> 15 & 1) << 2
            else: t = a-v-c; f = 2 | (t < 0) | (((a & 0xFFF)-(v & 0xFFF)-c) < 0) << 4 | (((a ^ v) & (a ^ t)) >> 15 & 1) << 2
            t &= 0xFFFF; s16('HL', t); r['F'] = f | t >> 8 & 128 | (64 if not t else 0); return 7
        if op in (0xA0, 0xA8): v = rd(g16('HL')); wr(g16('DE'), v); d = 1 if op == 0xA0 else -1; s16('HL', g16('HL')+d); s16('DE', g16('DE')+d); s16('BC', g16('BC')-1); r['F'] = r['F'] & 0xC1 | (4 if g16('BC') else 0); return 2
        if op in (0x67, 0x6F):
            a = g16('HL'); v = rd(a); A = r['A']
            if op == 0x67: n = v >> 4 | (A & 15) << 4; A = A & 0xF0 | v & 15
            else: n = v << 4 & 0xF0 | A & 15; A = A & 0xF0 | v >> 4
            wr(a, n); r['A'] = A; r['F'] = r['F'] & 1 | A & 128 | (64 if not A else 0) | PAR[A] << 2; return 4
        raise Perdido
    if z == 0:
        if cond(y): r['PC'] = pop()
        return 1
    if z == 1:
        if not y & 1:
            v = pop()
            if y == 6: r['A'], r['F'] = v >> 8, v & 0xD7
            else: s16(RP[y >> 1], v)
            return 0
        if y == 1: r['PC'] = pop(); return 0
        if y == 3:
            for k in 'BCDEHL': r[k], r[k+'_'] = r[k+'_'], r[k]
            return 0
        if y == 5: r['PC'] = g16(hl); return 0
        r['SP'] = g16(hl); return 2
    if z == 2 or op == 0xC3:
        a = imm16()
        if op == 0xC3 or cond(y): r['PC'] = a
        return 0
    if z == 3:
        if y == 2: ciclo('O', r['A'] << 8 | imm(), r['A'], 255); return 0
        if y == 3: r['A'] = ciclo('I', r['A'] << 8 | imm()); return 0
        if y == 4: l = rd(r['SP']); h = rd(r['SP']+1); v = g16(hl); wr(r['SP']+1, v >> 8); wr(r['SP'], v); s16(hl, l | h << 8); return 3
        if y == 5: a, v = g16('DE'), g16('HL'); s16('DE', v); s16('HL', a); return 0
        r['iff'] = y & 1; r['ei'] = y & 1; return 0
    if z == 4 or op == 0xCD:
        a = imm16()
        if op == 0xCD or cond(y): push(r['PC']); r['PC'] = a
        return 2
    if z == 5:
        if y & 1: raise Perdido
        if y == 6: push(r['A'] << 8 | r['F'], 0xD7)
        else: push(g16(RP[y >> 1]))
        return 1
    if z == 6: alu(y, imm()); return 0
    push(r['PC']); r['PC'] = op & 0x38; return 1
REGS = ('A','F','B','C','D','E','H','L','A_','F_','B_','C_','D_','E_','H_','L_','IX','IY','SP')
def inicio(): return {**dict.fromkeys(REGS), 'PC':0, 'I':0, 'im':0, 'iff':0, 'ei':0, 'halt':0}
class Seq:
    """sequencia de ciclos de barramento, independente do relogio. pin = nivel de /INT visto; nmi = borda guardada."""
    def __init__(s): s.r = inicio(); s.ack = (); s.ev = None; s.R = 0; s.rf = None; s.cy = None; s.need = 0; s.acha(0)
    def acha(s, ex):
        try: exe(dict(s.r), s.ack, s.ev)
        except Falta as f: s.cy = f.args[0]
        s.need = {'F':9, 'R':9, 'W':9, 'I':10, 'O':10, 'A':12}[s.cy[0]]
        if ex > 3: s.need += 4
        elif s.ack and s.ack[0] in (0xDD, 0xFD): s.need += 2
    def fecha(s, v, irq, nmi):
        """termina o ciclo atual com o dado v; devolve True se atendeu a NMI."""
        t = s.cy[0]
        if t in 'WO' or (t == 'F' and (s.r['halt'] or s.ev == 'n')) or (t == 'A' and s.r['im'] == 1): v = 0
        if v is None: raise Perdido
        s.rf = s.r['I'] << 8 | s.R if t == 'F' else None
        if t in 'FA': s.R = s.R & 128 | s.R+1 & 127
        s.ack += (v,); r = dict(s.r); ex = 0; at = False
        try: ex = exe(r, s.ack, s.ev)
        except Falta: s.acha(0); return at
        s.r = r; s.ack = (); s.ev = None
        if nmi: s.ev = 'n'; at = True
        elif irq and r['iff'] and not r['ei']: s.ev = 'i'
        s.acha(ex); return at
class CPU(M):
    D = (14,15,12,8,7,9,10,13); AD = seq(30,40)+seq(1,5); ent = D+(6,16,17,24,25,26); sai = D+AD+(18,19,20,21,22,23,27,28); bi = D
    # 16 INT, 17 NMI, 18 HALT, 19 MREQ, 20 IORQ, 21 RD, 22 WR, 23 BUSACK, 24 WAIT, 25 BUSREQ, 26 RESET, 27 M1, 28 RFSH
    def zera(s): s.q = None; s.st = 'x'; s.c = 0; s.need = 0; s.nr = 0; s.nm = 0; s.irq = 0; s.rf = None
    def passo(s, p):
        ck = s.desce(p, 6); r = dict.fromkeys(s.sai)
        if s.desce(p, 17) and s.st != 'x': s.nm = 1
        if not p[26]:
            if ck: s.nr = min(9, s.nr+1)
            if s.nr >= 5: s.st = 'r'; s.nm = 0
            else: s.st = 'x'
            s.c = s.need = s.irq = 0; s.rf = s.q = None
        elif s.st == 'r': s.st = 'c'; s.nr = 0; s.q = Seq(); s.need = 12
        elif ck and s.st == 'bus':
            s.c = min(12, s.c+1)
            if p[25]: s.st = 'c'; s.c = 2; s.need = 14
        elif ck and s.st == 'c':
            s.rf = None
            if s.c >= s.need:
                if p[24]: s.c = 1; s.irq = int(not p[16]); s.need = 99
            else:
                s.c += 1
                if p[24]: s.st = 'x'                              # /WAIT solto fora de hora
                elif s.c == 2 and s.need == 99:
                    s.q = copia(s.q)
                    try:
                        if s.q.fecha(by(p, s.D), s.irq, s.nm): s.nm = 0
                        s.need = s.q.need; s.rf = s.q.rf
                        if not p[25]: s.st = 'bus'
                    except (Perdido, TypeError): s.st = 'x'
        if p[26]: s.nr = 0
        H = lambda *l: r.update(dict.fromkeys(l, 'H'))
        if s.st == 'r': r.update(dict.fromkeys(s.D+s.AD, 'Z')); H(18,19,20,21,22,23,27,28)
        elif s.st == 'bus' and s.c >= 12: r.update(dict.fromkeys(s.D+s.AD+(19,20,21,22), 'Z')); r[23] = 'L'; H(27, 28)
        elif s.st == 'c' and s.c == 2 and s.rf is not None and p[25]: r.update(bits(s.rf, s.AD)); r[28] = 'L'; H(20, 21, 22, 23, 27)
        elif s.st == 'c' and s.c >= s.need:
            c = s.q.cy; t = c[0]; r.update(bits(c[1], s.AD)); H(23, 28); r[18] = b(not s.q.r['halt'])
            r.update({27: b(t not in 'FA'), 19: b(t in 'IOA'), 20: b(t not in 'IOA'), 21: b(t not in 'FRI'), 22: b(t not in 'WO')})
            if t in 'WO': r.update({o: b(c[2] >> k & 1) if c[3] >> k & 1 else None for k, o in enumerate(s.D)})
        return r
def copia(q): n = object.__new__(Seq); n.__dict__.update(q.__dict__); n.r = dict(q.r); return n
Seq.__repr__ = lambda s: repr(sorted((k, str(x)) for k, x in s.__dict__.items()))
def prog(org, *itens):
    m = {}; a = org; com = {}
    for x in itens:
        if isinstance(x, str): com[a] = x
        elif isinstance(x, tuple): a = x[0]                       # muda o endereco
        else:
            for y in x: m[a & 0xFFFF] = y; a += 1
    return m, com
def rcpu(mem, com, fim, ev={}, ports=0x3C):
    """ev: endereco de busca -> 'int' | 'nmi' | 'bus'."""
    def rot():
        m = dict(mem); c = {6:'C'}; q = Seq(); D_ = CPU.D; NOME = dict(F='busca', R='le', W='grava', I='entra', O='sai', A='aceita INT')
        o = [({26:0,24:0,25:1,16:1,17:1,6:0,**solta(D_)}, 'reset')]+[c]*6+[(c, 'em reset: enderecos soltos'), {26:1}]+[c]*11
        cmt = lambda: f"{NOME[q.cy[0]]} {q.cy[1]:04X}" + (f" = {q.cy[2]:02X}" if q.cy[0] in 'WO' else '') + (' ; '+com[q.cy[1]] if q.cy[0] == 'F' and not q.ack and q.cy[1] in com else '')
        o += [(c, cmt())]; irq = 0
        for _ in range(400):
            t, a = q.cy[:2]
            if t == 'F' and not q.ack and a == fim: return o
            e = ev.get(a) if t == 'F' and not q.ack and not q.ev else None; v = None; x = {}
            if t == 'F': v = m.get(a, 0)
            elif t == 'R': v = m[a]
            elif t == 'I': v = ports
            elif t == 'A': v = 0x40; x[16] = 1; irq = 0
            elif t == 'W': m[a] = q.cy[2]
            if e == 'nmi': o += [({17:0}, 'borda em /NMI'), {17:1}]
            if e == 'int': x[16] = 0; irq = 1
            if e == 'bus': x[25] = 0
            if v is not None: x.update(kv(D_, v))
            o += [{24:1, **x, **c}, {24:0, **c}]; n = 2
            if v is not None: o += [{**solta(D_), **c}]; n = 3
            q.fecha(v, irq, e == 'nmi')
            if e == 'bus':
                o += [c]*(12-n)+[(c, '/BUSACK: barramento solto'), ({25:1, **c}, 'devolve')]; n = 2; nd = 14
            else: nd = q.need
            o += [c]*(nd-n-1)+[(c, cmt())]
        raise Perdido
    return rot
def w16(x): return [x & 255, x >> 8]
# 1: barramento
g = ['LD SP', [0x31]+w16(0x0000), 'JP 5555', [0xC3]+w16(0x5555), (0x5555,), [0xC3]+w16(0xAAAA), (0xAAAA,), 'LD A,A5 / LD I,A', [0x3E,0xA5,0xED,0x47], 'NOP: refresh com I no endereco alto', [0x00]]
for a, d in ((0x0001,0x01),(0x0204,0x02),(0x0810,0x04),(0x2040,0x08),(0x8100,0x10),(0xFFFE,0x20),(0x7FFF,0x40),(0x0F0F,0x80)): g += [f'LD HL,{a:04X} / LD (HL),{d:02X}', [0x21]+w16(a)+[0x36,d]]
g += ['OUT (5A),A', [0xD3,0x5A], 'IN A,(C3)', [0xDB,0xC3], 'LD (1234),A', [0x32]+w16(0x1234), 'pedido de barramento', [0x00], 'HALT', [0x76]]
m1, c1 = prog(0, *g); fim1 = max(a for a, x in m1.items() if x == 0x76 and a > 0xAAAA)+1
bus1 = fim1-2
# 2: ULA e flags (PUSH AF mostra A e F)
g = [[0x31]+w16(0x8000), 'LD BC,0F81 / LD DE,7F01', [0x01]+w16(0x0F81), [0x11]+w16(0x7F01)]
P_ = [0xF5]
for n, by_ in (('LD A,81 / ADD A,C',[0x3E,0x81,0x81]),('ADC A,D',[0x8A]),('SUB E',[0x93]),('SBC A,B',[0x98]),('AND D',[0xA2]),('XOR B',[0xA8]),('OR C',[0xB1]),('CP D',[0xBA]),('INC A',[0x3C]),('DEC A',[0x3D]),('RLCA',[0x07]),('RRA',[0x1F]),('LD A,15 / ADD A,27',[0x3E,0x15,0xC6,0x27]),('DAA',[0x27]),('CPL',[0x2F]),('NEG',[0xED,0x44]),('RL C / LD A,C',[0xCB,0x11,0x79]),('SRL B / LD A,B',[0xCB,0x38,0x78]),('BIT 7,D',[0xCB,0x7A])): g += [n, by_, P_]
m2, c2 = prog(0, *g); fim2 = max(m2)+1
# 3: registradores
g = [[0x31]+w16(0x8000)]
L = lambda x: [y for op, v in zip((0x01,0x11,0x21), x) for y in [op]+w16(v)]
g += ['BC, DE, HL', L((0x5501,0xAA02,0x3304)), 'EXX e o outro banco', [0xD9], L((0xCC08,0x0F10,0xF020)), 'AF e o outro AF', [0x3E,0x5A,0xB7,0x08,0x3E,0xA5,0xB7], 'IX', [0xDD,0x21]+w16(0x9669), 'IY', [0xFD,0x21]+w16(0x6996),
      'PUSH de tudo', [0xF5,0xC5,0xD5,0xE5,0xDD,0xE5,0xFD,0xE5], 'troca de banco', [0x08,0xD9], [0xF5,0xC5,0xD5,0xE5], 'EX DE,HL', [0xEB], [0xE5], 'LD L,B / LD H,C', [0x68,0x61], [0xE5], 'ADD HL,DE', [0x19], [0xE5], 'POP BC', [0xC1], 'LD (IX+3),B', [0xDD,0x70,0x03], 'INC DE / DEC DE / PUSH DE', [0x13,0xD5]]
m3, c3 = prog(0, *g); fim3 = max(m3)+1
# 4: desvios, pilha, bloco e interrupcoes
m4, c4 = prog(0, [0x31]+w16(0x8000), 'CALL 0200', [0xCD]+w16(0x0200), 'XOR A', [0xAF], 'JR NZ (nao salta)', [0x20,0x10], 'JR Z', [0x28,0x02], (0x000D,), 'LD B,2 / DJNZ', [0x06,0x02], [0x10,0xFE], 'RST 38', [0xFF], 'LD HL,4000 / LD DE,5000 / LD BC,1 / LDI', [0x21]+w16(0x4000), [0x11]+w16(0x5000), [0x01]+w16(0x0001), [0xED,0xA0], 'JP 0100', [0xC3]+w16(0x0100),
    (0x0100,), 'IM 1 / EI', [0xED,0x56,0xFB], 'NOP com /INT baixo', [0x00], 'NOP com borda em /NMI', [0x00], 'LD A,40 / LD I,A / IM 2 / EI', [0x3E,0x40,0xED,0x47,0xED,0x5E,0xFB], [0x00], 'NOP com /INT baixo, modo 2', [0x00], 'HALT', [0x76], (0x0200,), 'RET', [0xC9])
m4b, c4b = prog(0x38, 'RST 38 e interrupcao modo 1: RET', [0xC9], (0x66,), 'NMI: RETN', [0xED,0x45], (0x4000,), [0xC7], (0x4040,), w16(0x0300), (0x0300,), 'interrupcao modo 2: RETI', [0xED,0x4D])
m4.update(m4b); c4.update(c4b); aa = [a for a, x in sorted(m4.items()) if x == 0 and 0x100 < a < 0x120]; fim4 = [a for a, x in m4.items() if x == 0x76][0]+1
TCPU = (('1_BUS', 'barramento, refresh, E/S, /BUSREQ e HALT', rcpu(m1, c1, fim1, {bus1:'bus'})), ('2_ULA', 'aritmetica, logica, rotacoes e flags', rcpu(m2, c2, fim2)),
        ('3_REGS', 'registradores, bancos alternativos, IX e IY', rcpu(m3, c3, fim3)), ('4_FLUXO', 'desvios, pilha, LDI, INT, NMI', rcpu(m4, c4, fim4, {aa[0]:'int', aa[1]:'nmi', aa[-1]:'int'})))
if __name__ != 'x':
    for t, n, r in TCPU: dupla(f'Z84C00_{t}', f'Z8400_{t}_X', 40, CPU, 29, 11, 'CPU: '+n, {6:'C'}, r)
