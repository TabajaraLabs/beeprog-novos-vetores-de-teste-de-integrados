"""Motor: gera vetores sozinho a partir de um modelo funcional (ATPG por simulacao de falhas)."""
import random, zlib
from ve import M, b, comb, portas

CIS = {}                                           # nome -> Chip
class Chip:
    def __init__(s, nome, n, mod, g=None, v=None, nota='', clk=None, rot=None, rnd=0, vmax=250, bus=None, ctl=(), sel=None, alias=(), cmos=True, ttl=True, fam='74', parado=None, nofault=(), so_rot=False):
        s.so_rot = so_rot
        s.nome, s.n, s.mod, s.nota = nome, n, mod, nota
        s.g = (n//2,) if g is None else (g if isinstance(g, tuple) else (g,)); s.v = (n,) if v is None else (v if isinstance(v, tuple) else (v,))
        s.clk = clk or {}; s.rot = rot; s.rnd = rnd; s.vmax = vmax; s.bus = bus; s.ctl = tuple(ctl); s.sel = sel; s.alias = tuple(alias); s.cmos, s.ttl, s.fam = cmos, ttl, fam
        s.parado = parado or {}; s.nofault = nofault; s.linhas = []
        assert nome not in CIS, nome
        usados = set(mod.ent) | set(mod.sai)
        assert not usados & (set(s.g) | set(s.v)), (nome, 'pino de alimentacao usado como sinal')
        assert all(1 <= i <= n for i in usados | set(s.g) | set(s.v)), (nome, 'pino fora do CI')
        CIS[nome] = s

def clona(m):
    o = object.__new__(type(m))
    for k, x in m.__dict__.items():
        if type(x) is list: x = [list(y) if type(y) is list else y for y in x]
        elif type(x) is dict: x = dict(x)
        o.__dict__[k] = x
    return o
def _passo(m, p, f):
    if f is None: r = m.passo(p); m.ant = dict(p); return r
    q = dict(p); t = f[0]
    if t == 'ent':
        if q[f[1]] is not None: q[f[1]] = f[2]
    elif t == 'curto' and q.get(f[1]) is not None and q.get(f[2]) is not None: q[f[1]] = q[f[2]] = q[f[1]] & q[f[2]]
    r = m.passo(q); m.ant = q
    if t == 'sai': r = dict(r); r[f[1]] = f[2]
    elif t == 'curto' and f[1] in r and f[2] in r:
        a, c = r[f[1]], r[f[2]]; r = dict(r)
        if a is None or c is None: r[f[1]] = r[f[2]] = None
        else: r[f[1]] = r[f[2]] = 'L' if 'L' in (a, c) else ('H' if 'H' in (a, c) else 'Z')
    elif t == 'bit':
        m.q[f[1]] = f[2]
    return r
def aplica(m, p, v, f=None, ordem='esq', rnd=None):
    """v: pino -> '0','1','C','K','.' ('.' = barramento solto). Mesma ordem do BeeProg+."""
    r = None
    for i in m.bi:
        if v[i] == '.' and p[i] is not None: p[i] = None; r = _passo(m, p, f)
    fix = sorted(i for i in m.ent if v[i] in '01')
    if ordem == 'dir': fix.reverse()
    elif isinstance(ordem, tuple): fix.remove(ordem[1]); fix = [ordem[1]] + fix if ordem[0] == 'pri' else fix + [ordem[1]]
    elif ordem == 'sorte': rnd.shuffle(fix)
    for i in fix:
        x = int(v[i])
        if p[i] != x: p[i] = x; r = _passo(m, p, f)
    for i in sorted(m.ent):
        if v[i] == 'C': p[i] = 1; _passo(m, p, f); p[i] = 0; r = _passo(m, p, f)
        elif v[i] == 'K': p[i] = 0; _passo(m, p, f); p[i] = 1; r = _passo(m, p, f)
    if r is None: r = _passo(m, p, f)
    return r
def estado(m): return repr([(k, x) for k, x in sorted(m.__dict__.items()) if k != 'ant'])

class Gera:
    def __init__(s, c):
        s.c = c; mod = c.mod; s.R = random.Random(zlib.crc32(c.nome.encode()))
        s.ent = sorted(mod.ent); s.bi = set(mod.bi); s.livre = [i for i in s.ent if i not in s.bi and i not in c.clk]
        s.m = mod(); s.p = {i: None if i in s.bi else 0 for i in s.ent}; s.m.passo(s.p); s.m.ant = dict(s.p)
        s.v = {i: '.' if i in s.bi else ('1' if c.clk.get(i) == 'K' else '0') for i in s.ent}
        s.v.update({k: str(x) for k, x in c.parado.items()})
        s.l = []; s.com = []; s.inc = {}
        P = lambda i: i in mod.ent or i in mod.sai
        fs = [('ent', i, x) for i in s.ent for x in (0, 1)] + [('sai', o, x) for o in mod.sai for x in 'LH']
        fs += [('curto', i, i+1) for i in range(1, c.n) if i != c.n//2 and not ({i, i+1} & s.bi) and ((i in mod.ent and i+1 in mod.ent) or (i in mod.sai and i+1 in mod.sai))]
        fs += [('curto', i, i+1) for i in range(1, c.n) if i != c.n//2 and {i, i+1} <= s.bi]
        q = getattr(s.m, 'q', None)
        if type(q) is list and q and type(q[0]) is not list: fs += [('bit', k, x) for k in (range(len(q)) if len(q) <= 200 else sorted((lambda z: random.Random(1861).sample(z, min(100, len(z))))(getattr(mod, 'fbits', range(len(q)))))) for x in (0, 1)]
        if not c.bus and not getattr(s.m, '__dict__', {}).keys() - {'ant'}:      # combinacional: descarta curto indetectavel
            def ve(f):
                for _ in range(1500):
                    pr = s.R.choice((.06, .5, .5, .94)); v = {i: int(s.R.random() < pr) for i in s.ent}
                    v[f[1]] = 0; v[f[2]] = 1
                    if s.R.random() < .5: v[f[1]], v[f[2]] = 1, 0
                    q = dict(v); q[f[1]] = q[f[2]] = 0
                    if s.m.passo(v) != s.m.passo(q): return True
                return False
            fs = [f for f in fs if f[0] != 'curto' or f[1] not in s.ent or ve(f)]
        s.fs = fs; s.viva = []
        for f in fs:
            m = mod(); p = {i: None if i in s.bi else 0 for i in s.ent}; _passo(m, p, f); s.viva.append((f, m, p))
    def corrida(s, v, rapido=False):
        ref = None
        muda = [i for i in s.ent if v[i] in '01' and s.p[i] != int(v[i])]
        extra = () if rapido else tuple((k, i) for i in muda for k in ('pri', 'ult'))
        for o in ('esq', 'dir') + ('sorte',) * (3 if rapido else 12) + extra:
            m = clona(s.m); p = dict(s.p); r = aplica(m, p, v, None, o, s.R); a = (estado(m), sorted((k, str(x)) for k, x in r.items()))
            if ref is None: ref = a; s._r = r
            elif a != ref: return True
        # contencao: testador e CI no mesmo pino em niveis opostos
        for i in s.bi:
            if v[i] != '.' and s._r[i] in ('L', 'H') and s._r[i] != b(int(v[i])): return True
        return False
    def detecta(s, v, r, lista):
        n = 0
        lidos = [o for o in s.c.mod.sai if r[o] is not None and v.get(o, '.') == '.']
        for f, m, p in lista:
            rr = aplica(clona(m), dict(p), v, f)
            if any(rr[o] is not None and rr[o] != r[o] for o in lidos): n += 1
        return n
    def emite(s, v, com='', ok=False):
        assert ok or not s.corrida(v), (s.c.nome, len(s.l), 'corrida', com, v)
        r = aplica(s.m, s.p, v); lidos = [o for o in s.c.mod.sai if r[o] is not None and v.get(o, '.') == '.']
        nova = []
        for f, m, p in s.viva:
            rr = aplica(m, p, v, f)
            if any(rr[o] is not None and rr[o] != r[o] for o in lidos): continue
            # saida presa num estado desconhecido, mas o CI bom ja mostrou L e H nela: a falha aparece
            for o in lidos:
                if rr[o] is None: s.inc.setdefault((f, o), set()).add(r[o])
                elif rr[o] != 'Z': s.inc.pop((f, o), None)
            if f[0] != 'curto' and any(len(s.inc.get((f, o), ())) > 1 for o in lidos): continue
            nova.append((f, m, p))
        ganho = len(s.viva) - len(nova); s.viva = nova
        c = ['X'] * s.c.n
        for i, x in v.items(): c[i-1] = 'X' if x == '.' else x
        for o in lidos: c[o-1] = r[o]
        for i in s.c.g: c[i-1] = 'G'
        for i in s.c.v: c[i-1] = 'V'
        for i, x in getattr(s.c, 'fixo', {}).items(): c[i-1] = x
        s.l.append(''.join(c)); s.com.append(com); s.v = {i: {'C': '0', 'K': '1'}.get(x, x) for i, x in v.items()}; return ganho
    def vet(s, kw, com=''):
        v = dict(s.v); v.update({k: str(x) for k, x in kw.items()})
        # regra do PG4UW: C so depois de 0, K so depois de 1
        ruim = {i: '01'[v[i] == 'K'] for i in s.ent if v[i] in 'CK' and (not s.l or s.v[i] != '01'[v[i] == 'K'])}
        if ruim: s.emite({**s.v, **ruim})
        return s.emite(v, com)
    # -- combinacional: cobre todas as combinacoes de cada cone de ate 6 entradas
    def suporte(s):
        m = s.m; sup = {o: set() for o in s.c.mod.sai}
        for _ in range(300):
            pr = s.R.choice((.05, .5, .5, .95)); p = {i: int(s.R.random() < pr) for i in s.ent}; r = m.passo(p)
            for i in s.ent:
                q = dict(p); q[i] ^= 1; r2 = m.passo(q)
                for o in sup:
                    if r[o] != r2[o]: sup[o].add(i)
        return {o: sorted(x) for o, x in sup.items()}
    def combinacional(s):
        sup = s.suporte(); falta = {}
        for o, x in sup.items():
            if len(x) <= 6: falta.setdefault(tuple(x), set(range(1 << len(x))))
        larg = max((len(x) if x else 99 for x in sup.values()), default=0)
        s.emite({i: '0' for i in s.ent}); s.emite({i: '1' for i in s.ent})
        def risca(v):
            for x, f in falta.items(): f.discard(sum(int(v[i]) << k for k, i in enumerate(x)))
        risca({i: '0' for i in s.ent}); risca({i: '1' for i in s.ent})
        while any(falta.values()):
            v = {}; 
            for x, f in sorted(falta.items(), key=lambda t: (-len(t[1]), t[0])):
                if f and not any(i in v for i in x):
                    k = s.R.choice(sorted(f)); v.update({i: str(k >> j & 1) for j, i in enumerate(x)})
            for i in s.ent: v.setdefault(i, str(s.R.randint(0, 1)))
            s.emite(v); risca(v)
        if larg > 6:
            sel = s.c.sel or ()
            if sel:
                res = [i for i in s.ent if i not in sel]
                for k in range(1 << len(sel)):
                    base = {i: str(k >> j & 1) for j, i in enumerate(sel)}; d = {i: s.R.randint(0, 1) for i in res}
                    for inv in (0, 1): s.emite({**base, **{i: str(x ^ inv) for i, x in d.items()}})
            if sel:                                    # dados todos iguais: pega entradas de cascata e enables
                for k in range(1 << len(sel)):
                    for x in '01':
                        v = {**{i: x for i in res}, **{i: str(k >> j & 1) for j, i in enumerate(sel)}}
                        if not s.corrida(v) and (s.detecta(v, s._r, s.viva) or (s.c.nome in ('4063', '4585') and None not in s._r.values())): s.emite(v, ok=True)
            for _ in range(s.c.rnd or 24): s.emite({i: str(s.R.randint(0, 1)) for i in s.ent})
        if larg > 6: s.dirigida()
        s.busca(estag=25)
    def dirigida(s):
        def tenta(v):
            if not s.viva or s.corrida(v): return
            if s.detecta(v, s._r, s.viva): s.emite(v, ok=True)
        for x in '01':
            for i in s.ent: tenta({k: ('1' if x == '0' else '0') if k == i else x for k in s.ent})
        for f in [f for f, _, _ in s.viva if f[0] == 'ent']:
            if f not in [g for g, _, _ in s.viva]: continue
            for _ in range(3000):
                pr = s.R.choice((.06, .12, .5, .88, .94)); v = {i: int(s.R.random() < pr) for i in s.ent}
                if v[f[1]] == f[2]: continue
                r = s.m.passo(v); q = dict(v); q[f[1]] = f[2]; r2 = s.m.passo(q)
                if any(None not in (r[o], r2[o]) and r[o] != r2[o] for o in r): tenta({i: str(x) for i, x in v.items()}); break
    # -- busca dirigida pelas falhas que ainda escapam
    def candidato(s, muda=None):
        v = dict(s.v); R = s.R; c = s.c
        if c.bus:
            if muda is None: muda = R.random() < .35
            if muda:                                   # muda controle com o barramento solto
                for i in s.bi: v[i] = '.'
                for i in s.livre:
                    if R.random() < .4: v[i] = str(R.randint(0, 1))
            else:
                p = {i: (None if v[i] == '.' else int(v[i])) for i in s.ent}; e = c.bus(p)
                for i in s.bi: v[i] = str(R.randint(0, 1)) if i in e else '.'
                for i in s.livre:
                    if i not in c.ctl and R.random() < .3: v[i] = str(R.randint(0, 1))
        else:
            pr = R.choice((.15, .3, .5, 1 / max(1, len(s.livre))))
            for i in s.livre:
                if R.random() < pr: v[i] = str(R.randint(0, 1))
        for i, pol in c.clk.items():
            rep = '1' if pol == 'K' else '0'
            v[i] = pol if s.l and s.v[i] == rep and R.random() < .6 / (1 if len(c.clk) < 2 else 1.3) else rep
            if R.random() < .06: v[i] = '0' if pol == 'K' else '1'
        return v
    def busca(s, estag=150, n=10):
        seco = 0; ult = -9; foto = (len(s.l), clona(s.m), dict(s.p), dict(s.v), list(s.viva))
        while s.viva and seco < estag and len(s.l) < s.c.vmax:
            if s.c.bus and s.c.ctl and len(s.l) - ult > 7:            # vira o barramento de tempos em tempos
                for _ in range(30):
                    v = s.candidato(True)
                    if any(v[i] != s.v[i] for i in s.c.ctl) and not s.corrida(v): break
                else: v = None
                ult = len(s.l)
                if v: s.emite(v, ok=True); seco = max(0, seco - .5); continue
            am = s.viva if len(s.viva) <= 24 else s.R.sample(s.viva, 24); melhor = None
            for _ in range(n):
                v = s.candidato()
                if v == s.v or s.corrida(v, True): continue
                g = s.detecta(v, s._r, am) + .01 * sum(1 for o, x in s._r.items() if x is not None) / 30
                if melhor is None or g > melhor[0]: melhor = (g, v)
            if not melhor: seco += 1; continue
            if s.corrida(melhor[1]): seco += .3; continue
            if s.emite(melhor[1], ok=True) == 0: seco += 1
            else: seco = 0; foto = (len(s.l), clona(s.m), dict(s.p), dict(s.v), [(f, clona(m), dict(p)) for f, m, p in s.viva])
        k, s.m, s.p, s.v, s.viva = foto; del s.l[k:]; del s.com[k:]        # corta o rabo que nao pegou nada
    # -- o testador nao garante o nivel dos pinos antes do 1o vetor: o teste nao pode depender dele (v1.05)
    def zero(s):
        v = ['X'] * s.c.n
        for i in s.ent:
            if i not in s.bi: v[i-1] = '0'
        for i in s.c.g: v[i-1] = 'G'
        for i in s.c.v: v[i-1] = 'V'
        for i, x in getattr(s.c, 'fixo', {}).items(): v[i-1] = x
        return ''.join(v)
    def depende(s, vezes=12):
        mod = s.c.mod
        for t in range(vezes):
            R = random.Random(t); m = mod(); p = {i: None if i in s.bi else (t if t < 2 else R.randint(0, 1)) for i in s.ent}; m.ant = dict(p); m.passo(p); m.ant = dict(p)
            for l in s.l[:60]:
                v = {i: l[i-1] if l[i-1] in '01CK' else '.' if i in s.bi else str(p[i]) for i in s.ent}
                r = aplica(m, p, v, None, ('esq', 'dir', 'sorte')[t % 3], R)
                if any(l[o-1] in 'LHZ' and r[o] != l[o-1] for o in mod.sai): return True
        return False
    def faz(s):
        c = s.c
        if c.rot:
            for x in c.rot():
                com = ''
                if isinstance(x, tuple): x, com = x
                s.vet(x, com)
        seq = bool(c.clk) or c.bus or any(k != 'ant' for k in s.m.__dict__)
        if not seq and not c.rot: s.combinacional()
        elif seq and not c.so_rot:
            s.busca()
            k = len(s.l)
            for _ in range(c.rnd or (10 if c.clk else 14)):         # sobra aleatoria: pega o que o modelo de falhas nao preve
                for _t in range(20):
                    v = s.candidato()
                    if v != s.v and not s.corrida(v): s.emite(v, ok=True); break
        tot = len(s.fs); esc = [f for f, _, _ in s.viva]
        if s.depende(): s.l.insert(0, s.zero()); s.com.insert(0, 'todas as entradas em 0: ponto de partida conhecido')
        assert not s.depende(), (c.nome, 'depende do nivel dos pinos antes do 1o vetor')
        c.linhas = s.l; c.com = s.com; c.cob = (tot - len(esc), tot); c.esc = esc; return c
