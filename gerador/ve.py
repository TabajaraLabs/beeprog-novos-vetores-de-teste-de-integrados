#!/usr/bin/env python3
"""vetores_elnec v1.06 (25/12/2026) - Tabajara Labs
Le, confere, simula e gera bibliotecas de vetores (.lib) do PG4UW / BeeProg+ (Elnec).

  python3 ve.py confere  arquivo.lib [...]   sintaxe e regras de pulso
  python3 ve.py simula   arquivo.lib [...]   roda contra os modelos + cobertura
  python3 ve.py gera     PASTA               grava as bibliotecas tab_*.lib

A sequencia simulada e a descrita no exampl_e.lib da Elnec:
  GND -> VCC -> entradas 0/1 pino a pino (esq->dir) -> pulsos C/K pino a pino -> leitura.
Um modelo = funcao logica tirada do datasheet. Estado desconhecido = None (power-up):
se o vetor exigir L/H antes de o CI ser inicializado, a simulacao acusa.
"""
import re, sys, os, random

# ------------------------------------------------------------------ leitura
def le(fn):
    cab, cis, cur = {}, [], None
    for n, l in enumerate(open(fn, encoding='latin-1').read().replace('\r', '').split('\n'), 1):
        s = l.split(';', 1)[0].strip()
        if not s: continue
        if s[0] == '.':
            p = s[1:].split()
            cur = dict(nome=p[0].upper(), pinos=int(p[1]), linha=n, vet=[]); cis.append(cur)
        elif cur is None:
            k, v = s.split('=', 1); cab[k.strip().lower()] = v.strip()
        else:
            s = re.sub(r'^[vV]\d{3}\s+', '', s)
            cur['vet'].append((n, s.replace(' ', '').upper()))
    return cab, cis

def confere(cab, cis, fn=''):
    e = []
    num = lambda k: int(re.match(r'\d+', cab.get(k, '0')).group())
    if cab.get('name', '').lower() != os.path.basename(fn).lower(): e.append('name diferente do nome do arquivo')
    if cab.get('type', '').lower() != 'vector': e.append('type tem que ser vector')
    if not 2300 <= num('vcc') <= 5500: e.append('vcc fora de 2300..5500 mV')
    if not 0 < num('icc') <= 300: e.append('icc fora de 1..300 mA')
    if len(cis) > 200: e.append(f'{len(cis)} CIs: o PG4UW so lista os 200 primeiros (medido em 25/12/2026)')
    if cab.get('compatibility', '').upper() not in ('TTL', 'CMOS'): e.append('compatibility: TTL ou CMOS')
    for ci in cis:
        def er(n, t): e.append(f"{ci['nome']} linha {n}: {t}")
        if len(ci['nome']) > 20: er(ci['linha'], 'nome com mais de 20 caracteres')
        if ci['pinos'] > 48: er(ci['linha'], 'mais de 48 pinos')
        if len(ci['vet']) > 1000: er(ci['linha'], 'mais de 1000 vetores (V000..V999)')
        ant = [None] * ci['pinos']
        for n, v in ci['vet']:
            if len(v) != ci['pinos']: er(n, f'{len(v)} caracteres para {ci["pinos"]} pinos'); continue
            if set(v) - set('GVX01CKLHZ'): er(n, 'caractere invalido')
            for c in 'GV':
                if c not in v and any(c in w for _, w in ci['vet']): er(n, f'sem {c}')     # sem alimentacao nenhuma vale (LEDs, exampl_e.lib)
            for i, c in enumerate(v):
                if c == 'C' and ant[i] not in ('0', 'C'): er(n, f'pino {i+1}: C exige 0 (ou C) no vetor anterior')
                if c == 'K' and ant[i] not in ('1', 'K'): er(n, f'pino {i+1}: K exige 1 (ou K) no vetor anterior')
            ant = v
    return e

# ------------------------------------------------------------------ modelos (do datasheet)
def b(x): return None if x is None else ('H' if x else 'L')
class M:
    """ent/sai = numeros de pino. passo(p) recebe {pino:0/1} e devolve {pino:'L'/'H'/'Z'/None}."""
    ent = (); sai = (); bi = ()                    # bi = pinos nas duas listas (barramento)
    def __init__(s): s.ant = {i: 0 for i in s.ent}; s.zera()
    def zera(s): pass
    def sobe(s, p, k): return not s.ant[k] and p[k]
    def desce(s, p, k): return s.ant[k] and not p[k]

def comb(ents, tab):
    class X(M):
        ent = ents; sai = tuple(tab)
        def passo(s, p): return {o: f(p) for o, f in tab.items()}
    return X
def portas(l, f): return comb(tuple(i for g in l for i in g[1:]), {g[0]: (lambda p, g=g: f(*[p[i] for i in g[1:]])) for g in l})
M7400 = portas([(3,1,2),(6,4,5),(8,9,10),(11,12,13)], lambda a, c: b(not (a and c)))
M7402 = portas([(1,2,3),(4,5,6),(10,8,9),(13,11,12)], lambda a, c: b(not (a or c)))
M7405 = portas([(2,1),(4,3),(6,5),(8,9),(10,11),(12,13)], lambda a: 'L' if a else 'Z')
M7486 = portas([(3,1,2),(6,4,5),(8,9,10),(11,12,13)], lambda a, c: b(a != c))
M74138 = comb((1,2,3,4,5,6), {o: (lambda p, k=k: b(not (p[6] and not p[4] and not p[5] and p[1]+2*p[2]+4*p[3] == k)))
                              for k, o in enumerate((15,14,13,12,11,10,9,7))})
_244 = {18:(2,1),16:(4,1),14:(6,1),12:(8,1),9:(11,19),7:(13,19),5:(15,19),3:(17,19)}
M74244 = comb((1,2,4,6,8,11,13,15,17,19), {o: (lambda p, a=a, g=g: 'Z' if p[g] else b(p[a])) for o, (a, g) in _244.items()})
class M7474(M):
    ent = (1,2,3,4,10,11,12,13); sai = (5,6,8,9)
    def zera(s): s.q = [None, None]
    def passo(s, p):
        r = {}
        for k, (cl, d, ck, pr, q, nq) in enumerate(((1,2,3,4,5,6), (13,12,11,10,9,8))):
            if p[cl] and p[pr] and s.sobe(p, ck): s.q[k] = p[d]
            if not p[cl]: s.q[k] = 0
            if not p[pr]: s.q[k] = 1
            r[q] = b(s.q[k]); r[nq] = None if s.q[k] is None else b(not s.q[k])
            if not p[cl] and not p[pr]: r[q] = r[nq] = 'H'; s.q[k] = None
        return r
class M74374(M):
    par = ((3,2),(4,5),(7,6),(8,9),(13,12),(14,15),(17,16),(18,19))
    ent = (1,11,3,4,7,8,13,14,17,18); sai = tuple(q for _, q in par)
    def zera(s): s.q = [None]*8
    def passo(s, p):
        if s.sobe(p, 11): s.q = [p[d] for d, _ in s.par]
        return {q: 'Z' if p[1] else b(s.q[k]) for k, (_, q) in enumerate(s.par)}
class M74161(M):
    ent = (1,2,3,4,5,6,7,9,10); sai = (11,12,13,14,15)
    def zera(s): s.n = None
    def passo(s, p):
        if s.sobe(p, 2) and p[1]:
            if not p[9]: s.n = p[3] + 2*p[4] + 4*p[5] + 8*p[6]
            elif p[7] and p[10] and s.n is not None: s.n = (s.n + 1) % 16
        if not p[1]: s.n = 0
        r = {o: None if s.n is None else b(s.n >> k & 1) for k, o in enumerate((14,13,12,11))}
        r[15] = None if s.n is None else b(s.n == 15 and p[10]); return r
class M74393(M):
    """Databook Motorola: conta na DESCIDA de /CP; MR alto zera e impede a contagem."""
    ent = (1,2,13,12); sai = (3,4,5,6,11,10,9,8)
    def zera(s): s.n = [None, None]
    def passo(s, p):
        r = {}
        for k, (cp, mr, qs) in enumerate(((1,2,(3,4,5,6)), (13,12,(11,10,9,8)))):
            if p[mr]: s.n[k] = 0
            elif s.desce(p, cp) and s.n[k] is not None: s.n[k] = (s.n[k] + 1) % 16
            for j, q in enumerate(qs): r[q] = None if s.n[k] is None else b(s.n[k] >> j & 1)
        return r
class M74670(M):
    """Databook Motorola: 4 palavras x 4 bits; /EW baixo grava na palavra (WB,WA); /ER baixo le (RB,RA)."""
    D = (15,1,2,3); Q = (10,9,7,6)
    ent = (15,1,2,3,14,13,12,5,4,11); sai = Q
    falha = None                                     # (palavra, bit, valor) = celula travada
    def zera(s): s.m = [[None]*4 for _ in range(4)]
    def passo(s, p):
        if not p[12]: s.m[p[14] + 2*p[13]] = [p[d] for d in s.D]
        if s.falha: w, k, v = s.falha; s.m[w][k] = v
        w = s.m[p[5] + 2*p[4]]
        return {q: 'Z' if p[11] else b(w[k]) for k, q in enumerate(s.Q)}
class M555(M):
    """TI SLFS022, tabela de funcao. DISCH = transistor aberto (Z) quando OUT = H."""
    ent = (2,4,6); sai = (3,7)
    def zera(s): s.q = None
    def passo(s, p):
        if not p[4]: s.q = 0
        elif not p[2]: s.q = 1
        elif p[6]: s.q = 0
        return {3: b(s.q), 7: None if s.q is None else ('Z' if s.q else 'L')}
class M556(M):
    """TI SLFS023: dois 555 independentes, GND 7 e VCC 14.  (TRIG, RESET, THRES, OUT, DISCH)"""
    ent = (2,4,6,8,10,12); sai = (1,5,9,13)
    def zera(s): s.q = [None, None]
    def passo(s, p):
        r = {}
        for k, (tr, rs, th, o, d) in enumerate(((6,4,2,5,1), (8,10,12,9,13))):
            if not p[rs]: s.q[k] = 0
            elif not p[tr]: s.q[k] = 1
            elif p[th]: s.q[k] = 0
            r[o] = b(s.q[k]); r[d] = None if s.q[k] is None else ('Z' if s.q[k] else 'L')
        return r
# LM339: saida em coletor aberto, baixa quando IN- > IN+  (saida, IN-, IN+)
M339 = portas([(2,4,5),(1,6,7),(14,8,9),(13,10,11)], lambda n, p: None if n == p else ('L' if n else 'Z'))
def ampcmp(l, alto):                             # saida, IN-, IN+  (alto = 'H' ou 'Z')
    return portas(l, lambda n, p: None if n == p else ('L' if n else alto))
P8 = [(1,2,3),(7,6,5)]                              # duplos: LM393, LM358
P14C = [(2,4,5),(1,6,7),(14,8,9),(13,10,11)]        # quadruplos como o LM339
P14A = [(1,2,3),(7,6,5),(8,9,10),(14,13,12)]        # quadruplos como o LM324
M393 = ampcmp(P8, 'Z'); M358 = ampcmp(P8, 'H'); M324 = ampcmp(P14A, 'H'); M3704 = ampcmp(P14C, 'H')
M311 = ampcmp([(7,3,2)], 'Z'); M714 = ampcmp([(6,2,3)], 'H')
def linha(ent, sais, en):                         # driver diferencial: entrada -> (direta, invertida)
    tab = {}
    for k, (i, (y, z)) in enumerate(zip(ent, sais)):
        tab[y] = lambda p, i=i, k=k: b(p[i]) if en(p, k) else 'Z'
        tab[z] = lambda p, i=i, k=k: b(not p[i]) if en(p, k) else 'Z'
    return comb(tuple(ent) + (4, 12), tab)
E31 = lambda p, k: p[4] or not p[12]              # EN alto OU /EN baixo
E74 = lambda p, k: p[4] if k < 2 else p[12]       # um enable por par
M31 = linha((1,7,9,15), ((2,3),(6,5),(10,11),(14,13)), E31); M174 = linha((1,7,9,15), ((2,3),(6,5),(10,11),(14,13)), E74)
R32 = [(3,1,2),(5,7,6),(11,9,10),(13,15,14)]        # receptor: saida, IN-, IN+
M32 = comb(tuple(i for g in R32 for i in g[1:]) + (4, 12), {o: (lambda p, n=n, q=q: ('Z' if not E31(p, 0) else None if p[n] == p[q] else b(p[q]))) for o, n, q in R32})
_a = comb((2,3,5,6,9,10,12,13), {1: lambda p: None if p[2]==p[3] else ('Z' if p[2] else 'L'), 7: lambda p: None if p[5]==p[6] else ('Z' if p[5] else 'L'),
          8: lambda p: None if p[9]==p[10] else b(p[10]), 14: lambda p: None if p[12]==p[13] else b(p[12])})
M3405 = _a
M2003 = portas([(17-k, k) for k in range(1, 8)], lambda a: 'L' if a else 'Z')
M1489 = portas([(3,1),(6,4),(8,10),(11,13)], lambda a: b(not a))
MULN = portas([(19-k, k) for k in range(1, 9)], lambda a: 'L' if a else 'Z')
M2068 = portas([(2,3),(8,6),(10,11),(16,15)], lambda a: 'L' if a else 'Z')
P175 = lambda p, o: p[4] if o in (3, 5) else p[12]
M175 = comb(tuple(i for g in R32 for i in g[1:]) + (4, 12), {o: (lambda p, o=o, n=n, q=q: ('Z' if not P175(p, o) else None if p[n] == p[q] else b(p[q]))) for o, n, q in R32})
M26LS30 = comb((2,3,6,7), {15: lambda p: 'Z' if p[3] else b(p[2]), 14: lambda p: 'Z' if p[3] else b(not p[2]),
                          10: lambda p: 'Z' if p[6] else b(p[7]), 11: lambda p: 'Z' if p[6] else b(not p[7])})
# MC3481: saida em emissor aberto; em nivel baixo ela so desliga, por isso nao e conferida (None)
M3481 = comb((3,4,5,11,12,13), {**{o: (lambda p, i=i, e=e: 'H' if p[i] and p[e] else None) for o, i, e in ((1,3,4),(7,5,4),(9,11,12),(15,13,12))}, **{o: (lambda p: 'H') for o in (2,6,10,14)}})
M3485 = comb((3,4,5,11,13), {**{o: (lambda p, i=i: 'H' if p[i] and p[4] else None) for o, i in ((1,3),(7,5),(9,11),(15,13))},
                             **{o: (lambda p, i=i: b(not (p[i] and p[4]))) for o, i in ((2,3),(6,5),(10,11),(14,13))}, 12: lambda p: 'Z'})
M3423 = comb((2,3,5), {8: lambda p: 'H' if p[5] or (p[2] and p[3]) else None, 6: lambda p: 'L' if p[5] or (p[2] and p[3]) else 'Z' if not p[3] else None})
M3425 = comb((2,3,4,5), {1: lambda p: 'H' if p[3] and p[2] else None, 6: lambda p: 'L' if not p[4] and p[5] else 'Z'})
M34161 = comb((2,3,7), {6: lambda p: 'Z' if p[2] != p[7] else 'L', 5: lambda p: 'Z' if p[3] != p[7] else 'L'})
class M26S10(M):
    ent = (2,7,9,15,4,5,11,13,12); sai = (2,7,9,15,3,6,10,14); bi = (2,7,9,15)
    ch = ((2,4,3),(7,5,6),(15,13,14),(9,11,10))      # barramento, dado do driver, saida do receptor
    def passo(s, p):
        r = {}
        for bu, d, o in s.ch:
            r[bu] = 'L' if not p[12] and p[d] else 'Z'
            lin = 0 if r[bu] == 'L' else p[bu]
            r[o] = None if lin is None else b(not lin)
        return r
class M3448(M):
    ent = (2,6,10,14,3,5,11,13,1,7,9,15,4,12); sai = (2,6,10,14,3,5,11,13); bi = sai
    ch = ((2,3,1),(6,5,7),(10,11,9),(14,13,15))      # dado, barramento, Send/Receive
    def passo(s, p):
        r = {}
        for d, bu, sr in s.ch:
            if p[sr]: r[bu] = b(p[d]); r[d] = 'Z'
            else: r[bu] = 'Z' if p[bu] is None else None; r[d] = b(p[bu])
            if p[sr] == 0 and p[bu] is None: r[bu] = None    # so a terminacao interna: nao conferir
        return r
class M7705(M):
    """TL7705A com SENSE em VCC: /RESET (5) e RESET (6) ativos enquanto /RESIN (2) = 0 ou CT (3) < 2,5 V."""
    ent = (2,3,7); sai = (5,6)
    def passo(s, p):
        a = not p[2] or not p[3] or not p[7]
        return {5: 'L' if a else 'Z', 6: 'H' if a else 'Z'}
MODELOS = {'7400':M7400,'7402':M7402,'7405':M7405,'7486':M7486,'74138':M74138,'74244':M74244,'7474':M7474,
           '74374':M74374,'74161':M74161,'74393':M74393,'74670':M74670,'74244_COMPLETO':M74244,
           'NE555':M555,'NE556':M556,'LM339':M339}
EQUIV = {}                                            # nome -> modelo, preenchido abaixo

# ------------------------------------------------------------------ simulador
def roda(ci, mod, x=0, ordem='esq', falha=None, rnd=None):
    """Devolve lista de erros (vazia = PASS). x = valor visto nas entradas marcadas X.
    falha: ('ent',pino,v) ('sai',pino,'L'/'H'/'Z') ('curto',p1,p2) entre pinos vizinhos."""
    m = mod() if not isinstance(mod, M) else mod
    p = {i: 0 for i in m.ent}
    def ve():
        q = dict(p)
        if falha:
            if falha[0] == 'ent': q[falha[1]] = falha[2]
            if falha[0] == 'curto' and None not in (q.get(falha[1]), q.get(falha[2])): q[falha[1]] = q[falha[2]] = q[falha[1]] & q[falha[2]]
        r = m.passo(q); m.ant = q
        for i in m.bi:
            if not falha and ordem == 'esq' and p[i] is not None and r[i] in ('L','H') and r[i] != b(p[i]): er.append((k, 0, i, p[i], 'CONTENCAO'))
        if falha:
            if falha[0] == 'sai': r[falha[1]] = falha[2]
            if falha[0] == 'curto' and falha[1] in r and falha[2] in r:
                a, c = r[falha[1]], r[falha[2]]
                if None not in (a, c): r[falha[1]] = r[falha[2]] = 'L' if 'L' in (a, c) else ('H' if 'H' in (a, c) else 'Z')
        return r
    er = []; k = 0
    for i in m.bi: p[i] = None
    r = ve()
    for k, (n, v) in enumerate(ci['vet']):           # pinagem: ler pino que nao e saida ou forcar uma saida
        for i, c in enumerate(v, 1):
            if (c in 'LHZ' and i not in m.sai) or (c in '01CK' and i in m.sai and i not in m.bi): er.append((k, n, i, c, 'pinagem'))
    if er: return er
    for k, (n, v) in enumerate(ci['vet']):
        for i in m.bi:
            if v[i-1] not in '01' and p[i] is not None: p[i] = None; r = ve()
        for i in m.ent:
            if i in m.bi: continue
            if v[i-1] == 'X': p[i] = x; r = ve()
            if v[i-1] == 'V': p[i] = 1; r = ve()
            if v[i-1] == 'G': p[i] = 0; r = ve()
        fix = [i for i in sorted(m.ent) if v[i-1] in '01']
        if ordem == 'dir': fix.reverse()
        if ordem == 'sorte': rnd.shuffle(fix)
        for i in fix: p[i] = int(v[i-1]); r = ve()
        for i in sorted(m.ent):
            if v[i-1] == 'C': p[i] = 1; ve(); p[i] = 0; r = ve()
            if v[i-1] == 'K': p[i] = 0; ve(); p[i] = 1; r = ve()
        for o in m.sai:
            if v[o-1] in 'LHZ' and r[o] != v[o-1]: er.append((k, n, o, v[o-1], r[o]))
    return er

def avalia(ci, mod):
    base = [roda(ci, mod, x) for x in (0, 1)]
    rnd = random.Random(1861)
    corrida = any(roda(ci, mod, 0, 'dir')) or any(roda(ci, mod, 0, 'sorte', None, rnd) for _ in range(30))
    # so conta falha em pino que o modelo tem; saida em Z: "aberta"
    fs = [('ent', i, v) for i in mod.ent for v in (0, 1)] + [('sai', o, v) for o in mod.sai for v in 'LH']
    P = lambda i: i in mod.ent or i in mod.sai
    fs += [('curto', i, i+1) for i in range(1, ci['pinos']) if i != ci['pinos']//2 and
           ((i in mod.ent and i+1 in mod.ent) or (i in mod.sai and i+1 in mod.sai))]
    esc = [f for f in fs if not roda(ci, mod, 0, falha=f)]
    if mod is M74670:
        for w in range(4):
            for k in range(4):
                for v in (0, 1):
                    m = M74670(); m.falha = (w, k, v); fs.append(('celula', w, k, v))
                    if not roda(ci, m): esc.append(fs[-1])
    return base, corrida, fs, esc

# ------------------------------------------------------------------ gerador
class Ger:
    """Monta vetores: poe(pino=valor...) altera entradas; vet() emite com as saidas do modelo."""
    def __init__(s, nome, pinos, mod, g, v, nota=''):
        s.nome, s.n, s.nota = nome, pinos, nota; s.m = mod(); s.g, s.v = g, v; s.p = {i: '.' if i in mod.bi else '0' for i in mod.ent}; s.l = []
        s.cor = {i: None if i in mod.bi else 0 for i in mod.ent}; s.m.passo(s.cor); s.m.ant = dict(s.cor)
    def _set(s, i, x): s.cor[i] = x; r = s.m.passo(dict(s.cor)); s.m.ant = dict(s.cor); return r
    def vet(s, com='', **kw):
        for k, x in kw.items(): s.p[int(k[1:])] = str(x)
        for i in sorted(s.p):
            if s.p[i] == '.': r = s._set(i, None)
        for i in sorted(s.p):
            if s.p[i] == 'V': r = s._set(i, 1)
        for i in sorted(s.p):
            if s.p[i] in '01': r = s._set(i, int(s.p[i]))
        for i in sorted(s.p):
            if s.p[i] == 'C': s._set(i, 1); r = s._set(i, 0)
            if s.p[i] == 'K': s._set(i, 0); r = s._set(i, 1)
        c = ['X'] * s.n
        for i, x in s.p.items(): c[i-1] = x if x != '.' else 'X'
        for o, x in r.items():
            if s.p.get(o, '.') == '.': c[o-1] = x or 'X'
        for i in s.g: c[i-1] = 'G'
        for i in s.v: c[i-1] = 'V'
        s.l.append(''.join(c) + (f' ; {com}' if com else ''))
        for i in s.p:                                # C volta a 0 e K volta a 1 (repouso)
            if s.p[i] == 'C': s.p[i] = '0'
            if s.p[i] == 'K': s.p[i] = '1'
    def txt(s): return f'.{s.nome} {s.n}' + (f' ; {s.nota}' if s.nota else '') + '\n' + '\n'.join(s.l) + '\n'

def g393():
    g = Ger('74393', 14, M74393, (7,), (14,), 'Dual 4-bit binary counter')
    g.vet('MR=1: zera as duas metades', p2=1, p12=1)
    g.vet('solta MR, mantem zero', p2=0, p12=0)
    g.vet('subida de /CP nao conta', p1=1); g.vet('descida de /CP conta: A=1', p1=0)
    for k in range(2, 17): g.vet(f'A={k%16}', p1='C')
    for k in range(1, 6): g.vet('', p1='C')
    g.vet('B: subida nao conta', p13=1); g.vet('B: descida conta (A fica em 5)', p13=0)
    for k in range(2, 17): g.vet(f'B={k%16}', p13='C')
    for k in range(10): g.vet('', p13='C')
    g.vet('B=10, A=5: zera so A', p2=1); g.vet('MR alto impede A de contar', p1='C'); g.vet('', p2=0)
    for k in range(15): g.vet('', p1='C')
    g.vet('A=15, zera so B', p12=1); g.vet('MR alto impede B de contar', p13='C'); g.vet('', p12=0)
    g.vet('zera A a partir de 15', p2=1); return g
def g670():
    g = Ger('74670', 16, M74670, (8,), (16,), '4x4 register file, 3-state')
    D = lambda x: {f'p{pin}': x >> k & 1 for k, pin in enumerate(M74670.D)}
    W = lambda a: dict(p14=a & 1, p13=a >> 1); R = lambda a: dict(p5=a & 1, p4=a >> 1)
    g.vet('repouso: /EW=1 /ER=1, saidas em Z', p12=1, p11=1)
    for pad, nome in (((1,2,4,8), 'um 1 que anda'), ((14,13,11,7), 'um 0 que anda'), ((5,10,3,12), 'xadrez'), ((10,5,12,3), 'xadrez inv.')):
        g.vet('', p11=1)
        for a in range(4):
            g.vet('', **W(a), **D(pad[a])); g.vet(f'grava {pad[a]:04b} na palavra {a} ({nome})', p12='K')
        g.vet('dado muda com /EW=1: nao pode gravar', **D(pad[0] ^ 15))
        for a in range(4): g.vet(f'le palavra {a}', p11=0, **R(a))
    g.vet('/ER=1: Z', p11=1); g.vet('', p11=0)
    g.vet('prepara: le 1, grava 2', **R(1), **W(2), **D(6)); g.vet('grava 2 sem mexer na leitura de 1', p12='K')
    g.vet('le 2', **R(2)); g.vet('escrita transparente: /EW=0', p12=0)
    g.vet('dado passa direto para Q', **D(9)); g.vet('trava', p12=1); g.vet('Q mantem 1001', **D(0)); return g
def g244():
    g = Ger('74244_COMPLETO', 20, M74244, (10,), (20,), 'inclui o 3-state que a 74_TTL.lib nao testa')
    A = (2,4,6,8,11,13,15,17); D = lambda x: {f'p{i}': x >> k & 1 for k, i in enumerate(A)}
    for x in [0, 255] + [1 << k for k in range(8)] + [255 ^ 1 << k for k in range(8)]: g.vet('', p1=0, p19=0, **D(x))
    for x in (0, 255):
        g.vet('/1G=1: grupo 1 em Z', p1=1, p19=0, **D(x)); g.vet('/2G=1: grupo 2 em Z', p1=0, p19=1)
        g.vet('os dois em Z', p1=1, p19=1)
    return g
def g555():
    g = Ger('NE555', 8, M555, (1,), (8,), 'so a logica; THRES alto = VCC direto; CONT = X')
    g.vet('RESET=0: OUT=L, DISCH conduz', p2=1, p4=0, p6=0); g.vet('memoria: continua L', p4=1)
    g.vet('TRIG<1/3: OUT=H, DISCH aberto', p2=0); g.vet('memoria: continua H', p2=1)
    g.vet('THRES>2/3: OUT=L', p6='V'); g.vet('memoria: continua L', p6=0)
    g.vet('dispara de novo', p2=0); g.vet('TRIG vence THRES', p6='V'); g.vet('solta TRIG: L', p2=1)
    g.vet('', p6=0); g.vet('dispara', p2=0); g.vet('RESET vence TRIG', p4=0); g.vet('', p2=1); g.vet('', p4=1); return g
def g556():
    g = Ger('NE556', 14, M556, (7,), (14,), 'dois 555; THRES alto = VCC direto; CONT = X')
    P = (dict(t='p6', r='p4', h='p2'), dict(t='p8', r='p10', h='p12'))
    g.vet('RESET=0 nos dois: OUT=L, DISCH conduz', p6=1, p8=1, p4=0, p10=0, p2=0, p12=0)
    g.vet('memoria: os dois continuam L', p4=1, p10=1)
    def seq(k, outro):
        n, a = 'AB'[k], P[k]; v = lambda c, q, x: g.vet(f'{n}: {c}', **{a[q]: x})
        v(f'TRIG<1/3: OUT=H, DISCH aberto ({outro})', 't', 0); v('memoria: continua H', 't', 1)
        v('THRES>2/3: OUT=L', 'h', 'V'); v('memoria: continua L', 'h', 0)
        v('dispara de novo', 't', 0); v('TRIG vence THRES', 'h', 'V'); v('solta TRIG: L', 't', 1); v('THRES volta a 0', 'h', 0)
        v('dispara', 't', 0); v('RESET vence TRIG', 'r', 0); v('solta TRIG', 't', 1); v('solta RESET: continua L', 'r', 1)
    seq(0, 'B parado em L'); seq(1, 'A parado em L')
    g.vet('B: dispara e fica em H', p8=0); g.vet('', p8=1); seq(0, 'B parado em H')
    g.vet('A: dispara e fica em H', p6=0); g.vet('', p6=1); g.vet('B: RESET com A em H', p10=0); g.vet('', p10=1); seq(1, 'A parado em H')
    return g
def g339():
    g = Ger('LM339', 14, M339, (12,), (3,), '4 comparadores, coletor aberto')
    par = ((4,5),(6,7),(8,9),(10,11))
    def v(x, c=''): g.vet(c, **{f'p{n}': 1 - (x >> k & 1) for k, (n, _) in enumerate(par)}, **{f'p{p}': x >> k & 1 for k, (_, p) in enumerate(par)})
    v(0, 'IN- > IN+: todas L'); v(15, 'IN+ > IN-: todas abertas (Z)')
    for k in range(4): v(1 << k); v(15 ^ 1 << k)
    return g

def gcmp(nome, pinos, mod, l, g, v, nota):
    G = Ger(nome, pinos, mod, g, v, nota)
    def e(x, c=''): G.vet(c, **{f'p{n}': 1 - (x >> k & 1) for k, (_, n, _p) in enumerate(l)}, **{f'p{p}': x >> k & 1 for k, (_, _n, p) in enumerate(l)})
    t = (1 << len(l)) - 1
    e(0, 'IN- > IN+: saidas em L'); e(t, 'IN+ > IN-: saidas em alto ou soltas')
    if len(l) > 1:
        for k in range(len(l)): e(1 << k); e(t ^ 1 << k)
    e(0); e(t); return G
def g7705(nome):
    g = Ger(nome, 8, M7705, (4,), (8,), 'supervisor de 5 V; nao mede o limiar de 4,55 V')
    g.p[7] = 'V'
    g.vet('/RESIN=0: reset ativo', p2=0, p3=0); g.vet('CT ainda baixo: continua em reset', p2=1)
    g.vet('CT alto: libera as duas saidas', p3=1); g.vet('CT baixo: reset de novo', p3=0)
    g.vet('', p3=1); g.vet('', p3=0); g.vet('/RESIN=0 de novo', p2=0); return g
def glinha(nome, mod, nota, dif=None):
    g = Ger(nome, 16, mod, (8,), (16,), nota); es = [i for i in mod.ent if i not in (4, 12)]
    def d(x, c='', **k):
        kw = {f'p{i}': x >> j & 1 for j, i in enumerate(es)} if not dif else {}
        if dif:
            for j, (_, n, p) in enumerate(dif): kw[f'p{n}'] = 1 - (x >> j & 1); kw[f'p{p}'] = x >> j & 1
        g.vet(c, **kw, **k)
    on = dict(p4=1, p12=1)
    for x in [0, 15] + [1 << k for k in range(4)] + [15 ^ 1 << k for k in range(4)]: d(x, **on)
    for a, c in ((0,1),(1,0),(0,0),(1,1)):
        for x in (5, 10): d(x, f'pino 4={a}, pino 12={c}', p4=a, p12=c)
    return g
def ganda(nome, pinos, mod, g, v, nota):          # entradas simples: tudo 0, tudo 1, um 1 e um 0 que andam
    G = Ger(nome, pinos, mod, g, v, nota); n = len(mod.ent); t = (1 << n) - 1
    for x in [0, t] + [1 << k for k in range(n)] + [t ^ 1 << k for k in range(n)]: G.vet('', **{f'p{i}': x >> k & 1 for k, i in enumerate(mod.ent)})
    return G
def g26s10():
    g = Ger('MC26S10', 16, M26S10, (1,8), (16,), '4 transceptores de barramento, coletor aberto'); D = (4,5,13,11); B = (2,7,15,9)
    k = lambda P, x: {f'p{i}': x >> j & 1 for j, i in enumerate(P)}
    g.vet('drivers desligados', p12=1)
    for x in (15, 0, 1, 2, 4, 8, 14, 13, 11, 7): g.vet('driver: dado 1 puxa o barramento para L', p12=0, **k(D, x))
    g.vet('/E=1 e dados em 0: solta o barramento', p12=1, **k(D, 0)); g.vet('/E=1 com dados em 1: continua solto', **k(D, 15)); g.vet('', **k(D, 0))
    for x in (0, 15, 1, 2, 4, 8, 14, 13, 11, 7): g.vet('receptor: saida = barramento invertido', **k(B, x))
    g.vet('solta', **{f'p{i}': '.' for i in B}); return g
def g3448():
    g = Ger('MC3448A', 16, M3448, (8,), (16,), '4 transceptores GPIB (IEEE-488)'); D = (2,6,10,14); B = (3,5,11,13); S = (1,7,9,15)
    k = lambda P, x: {f'p{i}': x >> j & 1 for j, i in enumerate(P)}; solto = lambda P: {f'p{i}': '.' for i in P}
    g.vet('recepcao, barramento solto', p4=1, p12=1, **k(S, 0))
    for x in (0, 15, 1, 2, 4, 8, 14, 13, 11, 7): g.vet('recebe: barramento -> dado', **k(B, x))
    g.vet('solta o barramento', **solto(B)); g.vet('passa para envio, dados soltos', **k(S, 15))
    for x in (0, 15, 1, 2, 4, 8, 14, 13, 11, 7): g.vet('envia: dado -> barramento', **k(D, x))
    g.vet('pull-up ativo desligado (coletor aberto)', p4=0, p12=0, **k(D, 5)); g.vet('', **k(D, 10))
    g.vet('solta os dados', **solto(D)); g.vet('volta para recepcao', **k(S, 0)); return g
def gfix(nome, pinos, mod, gg, vv, nota, passos):
    g = Ger(nome, pinos, mod, gg, vv, nota)
    for c, kw in passos: g.vet(c, **kw)
    return g
def velhos():                                     # DL128 (1998) e DL128/D: os que faltavam
    o = []
    def add(k, m, g): MODELOS[k] = m; o.append(g)
    add('MC26S10', M26S10, g26s10()); add('MC3448A', M3448, g3448())
    for k in ('SN75175','MC3486'): add(k, M175, glinha(k, M175, '4 receptores diferenciais, enable por par', R32))
    for k in ('ULN2803','ULN2804'): add(k, MULN, ganda(k, 18, MULN, (9,), (10,), '8 Darlingtons; COM (10) em VCC'))
    add('MC1416', M2003, ganda('MC1416', 16, M2003, (8,), (9,), '7 Darlingtons; COM (9) em VCC'))
    add('ULN2068', M2068, ganda('ULN2068', 16, M2068, (4,5,12,13), (1,9,14), '4 chaves Darlington; K em VCC'))
    for k in ('MC1489A','MC14C89B'): add(k, M1489, ganda(k, 14, M1489, (7,), (14,), '4 receptores RS-232; controle de resposta livre'))
    for k in ('AM26LS30','MC26LS30'):
        P = []
        for a, d in ((0,0),(1,1),(1,0),(0,1)): P.append(('modo diferencial', dict(p2=a, p7=d, p3=0, p6=0)))
        for e, h in ((1,0),(0,1),(1,1)):
            for a in (0, 1): P.append((f'/EN AB={e} /EN CD={h}', dict(p3=e, p6=h, p2=a, p7=a)))
        add(k, M26LS30, gfix(k, 16, M26LS30, (4,5,8), (1,), '2 drivers EIA-422; so o modo diferencial', P))
    add('MC3481', M3481, ganda('MC3481', 16, M3481, (8,), (16,), '4 drivers IBM 360/370; nivel baixo da saida nao e conferido'))
    add('MC3485', M3485, ganda('MC3485', 16, M3485, (8,), (16,), '4 drivers IBM 360/370; nivel baixo da saida direta nao e conferido'))
    add('MC3423', M3423, gfix('MC3423', 8, M3423, (7,), (1,), 'detector de sobretensao; nao mede o limiar', [('repouso', dict(p2=0,p3=0,p5=0)),('ativacao remota', dict(p5=1)),('', dict(p5=0)),
        ('Sense 1 sozinho nao dispara', dict(p2=1)),('Sense 1 e 2: dispara', dict(p3=1)),('', dict(p3=0)),('', dict(p2=0))]))
    add('MC3425', M3425, gfix('MC3425', 8, M3425, (7,), (8,), 'supervisor de sobre e subtensao; atrasos forcados', [('tudo normal', dict(p3=0,p2=0,p4=1,p5=0)),('sobretensao', dict(p3=1)),('com atraso vencido: aciona', dict(p2=1)),
        ('', dict(p2=0)),('', dict(p3=0)),('subtensao', dict(p4=0)),('com atraso vencido: indica', dict(p5=1)),('', dict(p5=0)),('', dict(p4=1))]))
    for k in ('MC34161','MC33161'):
        P = [('modo = GND: nao inversor', dict(p7=0,p2=0,p3=0))] + [('', dict(p2=a, p3=c)) for a, c in ((1,0),(0,1),(1,1),(0,0))] + [('modo = VCC: inversor', dict(p7='V'))] + [('', dict(p2=a, p3=c)) for a, c in ((1,0),(0,1),(1,1),(0,0))]
        add(k, M34161, gfix(k, 8, M34161, (4,), (8,), '2 monitores de tensao; modos GND e VCC', P))
    for k in ('MC3358','MC3458','MC33272A'): add(k, M358, gcmp(k, 8, M358, P8, (4,), (8,), '2 op-amps usados como comparador'))
    for k in ('MC33274A','MC33304'): add(k, M324, gcmp(k, 14, M324, P14A, (11,), (4,), '4 op-amps usados como comparador'))
    L6 = [(3,4,5),(12,11,10)]; L7 = [(1,2,3),(7,6,5),(9,10,11),(15,14,13)]
    M206, M207 = ampcmp(L6, 'H'), ampcmp(L7, 'H')
    add('MC33206', M206, gcmp('MC33206', 14, M206, L6, (7,), (6,9,13), '2 op-amps; enables em VCC')); add('MC33207', M207, gcmp('MC33207', 16, M207, L7, (12,), (4,8,16), '4 op-amps; enables em VCC'))
    return o
def lineares():
    o = [g555(), g556(), g339()]
    fam = [
     (('LM339','LM139','LM239','LM2901','LM3302','MC3302','TLC339','TLC354','TLC374'), 14, M339, P14C, (12,), (3,), '4 comparadores, coletor/dreno aberto'),
     (('TLC3704',), 14, M3704, P14C, (12,), (3,), '4 comparadores, saida push-pull'),
     (('LM393','LM193','LM293','LM2903','TLC352','TLC372','TLC393'), 8, M393, P8, (4,), (8,), '2 comparadores, coletor/dreno aberto'),
     (('TLC3702',), 8, type('M3702', (M358,), {}), P8, (4,), (8,), '2 comparadores, saida push-pull'),
     (('LM311','LM111','LM211','LP311'), 8, M311, [(7,3,2)], (1,4), (5,6,8), 'comparador; BALANCE e STROBE em VCC'),
     (('TL714',), 8, M714, [(6,2,3)], (5,), (8,), 'comparador rapido de 5 V'),
     (('LM358','LM158','LM258','LM2904','LT1013','TLC252','TLC272','TLC277','TLC27L2','TLC27M2','MC33072','MC34072','MC33172','MC33202','MC33502'), 8, M358, P8, (4,), (8,), '2 op-amps usados como comparador'),
     (('LM324','LM124','LM224','LM2902','MC3303','MC3403','TLC254','TLC274','TLC279','TLC27L4','TLC27M4','MC33074','MC34074','MC33174','MC33204'), 14, M324, P14A, (11,), (4,), '4 op-amps usados como comparador')]
    for ns, n, m, l, g, v, nota in fam:
        for k in ns:
            MODELOS[k] = m
            if k != 'LM339': o.append(gcmp(k, n, m, l, g, v, nota))
    for k, f in (('SE555',g555),('SA555',g555),('TLC555',g555),('TLC551',g555),('MC1455',g555),('SE556',g556),('SA556',g556),('TLC556',g556),('TLC552',g556),('MC3456',g556)):
        x = f(); x.nome = k; o.append(x); MODELOS[k] = M555 if f is g555 else M556
    for k, m, nota, df in (('AM26LS31',M31,'4 drivers EIA-422, 3-state',None),('MC75172B',M31,'4 drivers EIA-485, 3-state',None),
                           ('MC75174B',M174,'4 drivers EIA-485, enable por par',None),('AM26LS32',M32,'4 receptores EIA-422, 3-state',R32)):
        MODELOS[k] = m; o.append(glinha(k, m, nota, df))
    M201 = MODELOS['MC33201'] = ampcmp([(6,2,3)], 'H'); o.append(gcmp('MC33201', 8, M201, [(6,2,3)], (4,), (7,), '1 op-amp usado como comparador'))
    MODELOS['MC3405'] = M3405; o.append(gcmp('MC3405', 14, M3405, [(1,3,2),(7,6,5),(8,9,10),(14,13,12)], (11,), (4,), '2 comparadores (coletor aberto) + 2 op-amps'))
    for k in ('MC1413','ULN2003'): MODELOS[k] = M2003; o.append(ganda(k, 16, M2003, (8,), (9,), '7 Darlingtons; COM (9) em VCC'))
    MODELOS['MC1489'] = M1489; o.append(ganda('MC1489', 14, M1489, (7,), (14,), '4 receptores RS-232; controle de resposta livre'))
    MODELOS['TL7705A'] = M7705; o.append(g7705('TL7705A')); return o + velhos()
DL128D = '''LM311 LM211 LM393 LM293 LM2903 LM339 LM239 LM2901 MC3302 LM358 LM258 LM2904 LM324 LM224 LM2902 MC3403 MC3303
 MC33072 MC34072 MC33074 MC34074 MC33172 MC33174 MC33201 MC33202 MC33204 MC33502 MC1455 MC1413 MC1489 MC75172B MC75174B
 MC1489A MC26LS30 MC3423 MC34161 MC33161 MC33272A MC33274A'''.split()
DL128V = '''AM26LS30 AM26LS31 AM26LS32 MC14C89B MC1416 MC26S10 MC3358 MC3405 MC3425 MC3448A MC3456 MC3458 MC3481 MC3485 MC3486
 MC33206 MC33207 MC33304 SN75175 ULN2068 ULN2803 ULN2804'''.split()
CAB = """; {t}
; Gerado por vetores_elnec_v1.05.py - Tabajara Labs - 25/12/2026
; {s}
name          = {n}
type          = vector
vcc           = 5000 mV
icc           = {i} mA
compatibility = {c}

"""
CAL = """; Caracterizacao do proprio BeeProg+. RODAR COM O SOQUETE VAZIO.
.VAZIO_Z 14 ; esperado: PASS (nada ligado = flutuando)
ZZZZZZGZZZZZZV

.VAZIO_L 14 ; esperado: FAIL (pull-up tem que aparecer como H)
LLLLLLGLLLLLLV

.VAZIO_H 14 ; esperado: FAIL (pull-down tem que aparecer como L)
HHHHHHGHHHHHHV

.R_GND_Z 14 ; resistor de 1k entre pinos 1 e 7. FAIL = distingue L de Z; PASS = Z nao enxerga L
ZXXXXXGXXXXXXV

.NIVEIS 8 ; em SINGLE STEP, medir: pino 1 = nivel '1', 2 = nivel '0', 3 = pull-down, 8 = VCC
10XXXXGV

.NIVEL_PULLUP 8 ; em SINGLE STEP, medir o pino 3 = pull-up
10LXXXGV
"""
SIT = {'tab_ttl_v101.lib': '74244_COMPLETO aprovado no BeeProg+ com CI bom (25/12/2026); os demais, so simulados.',
       'tab_anl_v104.lib': 'NE555 e LM339 aprovados no BeeProg+ (25/12/2026); os demais, so simulados.',
       'tab_dl128D.lib': 'LM339 aprovado no BeeProg+ (25/12/2026); os demais, so simulados.',
       'tab_dl128.lib': 'SIMULADO, AINDA NAO TESTADO NO BEEPROG+ REAL.',
       'tab_cal_v101.lib': 'Usado no BeeProg+ em 25/12/2026.'}
def gera(pasta):
    libs = (('tab_ttl_v101.lib', 'CIs TTL que faltam (ou estao incompletos) nas bibliotecas da Elnec', 100, 'TTL', [g393, g670, g244]),
            ('tab_anl_v104.lib', 'Analogicos testados como logica', 100, 'TTL', lineares()),
            ('tab_dl128D.lib', 'CIs do databook ON Semiconductor DL128/D Rev. 7 (2002) testaveis com 5 V', 100, 'TTL', [g for g in lineares() if g.nome in DL128D]),
            ('tab_dl128.lib', 'CIs do databook Motorola DL128 (1998) que o DL128/D nao traz, testaveis com 5 V', 100, 'TTL', [g for g in lineares() if g.nome in DL128V]),
            ('tab_cal_v101.lib', 'Caracterizacao do testador', 20, 'TTL', None))
    for n, t, i, c, fs in libs:
        if os.path.exists(os.path.join(pasta, n)): print('ja existe, mantido:', n); continue
        s = CAB.format(t=t, n=n, i=i, c=c, s=SIT[n]) + (CAL if fs is None else '\n'.join((f() if callable(f) else f).txt() for f in fs))
        open(os.path.join(pasta, n), 'w', newline='').write(s.replace('\n', '\r\n')); print('gravado', n)

if __name__ == '__main__':
    lineares()
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'gera': gera(sys.argv[2]); sys.exit()
    for fn in sys.argv[2:]:
        cab, cis = le(fn); e = confere(cab, cis, fn)
        print(f'== {os.path.basename(fn)}: {len(cis)} CIs, {sum(len(c["vet"]) for c in cis)} vetores, {len(e)} problema(s) de formato')
        for x in e[:20]: print('  ', x)
        if sys.argv[1] == 'simula':
            for ci in cis:
                if ci['nome'] not in MODELOS: continue
                base, cor, fs, esc = avalia(ci, MODELOS[ci['nome']])
                print(f"  {ci['nome']:15s} {len(ci['vet']):4d} vet  {'PASS' if not base[0] and not base[1] else 'FALHA '+str((base[0] or base[1])[:3])}"
                      f"  ordem dos pinos: {'IMPORTA' if cor else 'indiferente'}  cobertura {len(fs)-len(esc)}/{len(fs)}"
                      + (f"  escapam: {esc[:8]}" if esc else ''))
