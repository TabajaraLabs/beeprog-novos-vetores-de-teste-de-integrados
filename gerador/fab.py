"""Fabricas de modelos: portas, flip-flops, registradores, contadores, barramentos."""
from motor import *
def ts(x, oe): return None if oe is None else (b(x) if oe else 'Z')
def oc(x): return None if x is None else ('Z' if x else 'L')
S = ((3,1,2),(6,4,5),(8,9,10),(11,12,13)); N = ((1,2,3),(4,5,6),(10,8,9),(13,11,12)); K4 = ((3,1,2),(4,5,6),(10,8,9),(11,12,13))
I6 = ((2,1),(4,3),(6,5),(8,9),(10,11),(12,13)); T3 = ((12,1,2,13),(6,3,4,5),(8,9,10,11)); Q2 = ((6,1,2,4,5),(8,9,10,12,13))
B18 = ((3,1,2),(6,4,5),(9,7,8),(11,12,13),(14,15,16),(17,18,19))
def E_(*a): return all(a)
def OU(*a): return any(a)
def porta(nome, n, l, f, saida=b, nota='', **k): return Chip(nome, n, portas(l, lambda *a: saida(f(*a))), nota=nota, **k)
nao = lambda f: (lambda *a: not f(*a))
def C(nome, n, ent, tab, nota='', **k): return Chip(nome, n, comb(tuple(ent), tab), nota=nota, **k)

# flip-flops: canais = dict(ck, d | (j,k), clr, pr, q, nq, en); nivel ativo de clr/pr = ba
def FF(canais, sobe=True, ba=0, nk=False, ambos='H', jf=None, ccomum=None):
    pinos = []
    for c in canais:
        for k in ('ck','d','j','k','clr','pr','en'):
            x = c.get(k)
            for i in (x if isinstance(x, tuple) else (x,)):
                if i and i not in pinos: pinos.append(i)
    class X(M):
        ent = tuple(pinos); sai = tuple(c[k] for c in canais for k in ('q','nq') if c.get(k))
        def zera(s): s.q = [None] * len(canais)
        def passo(s, p):
            r = {}
            for n, c in enumerate(canais):
                clr = 'clr' in c and p[c['clr']] == ba; pr = 'pr' in c and p[c['pr']] == ba
                bo = s.sobe(p, c['ck']) if sobe else s.desce(p, c['ck'])
                if bo and not clr and not pr and not ('en' in c and p[c['en']]):
                    if 'd' in c: s.q[n] = p[c['d']]
                    else:
                        g = lambda x: all(p[i] for i in x) if isinstance(x, tuple) else p[x]
                        j = g(c['j']) if not jf else jf[0](p); k = (g(c['k']) if not jf else jf[1](p)); k = (not k) if nk else k
                        s.q[n] = (None if s.q[n] is None else 1 - s.q[n]) if j and k else 1 if j else 0 if k else s.q[n]
                if clr: s.q[n] = 0
                if pr: s.q[n] = 1
                q = s.q[n]; a, z = b(q), None if q is None else b(not q)
                if clr and pr: a = z = ambos; s.q[n] = None
                if c.get('q'): r[c['q']] = a
                if c.get('nq'): r[c['nq']] = z
            return r
    return X
# registrador/latch: pares (d, q[, nq]); ck borda ou latch (transparente em nivel le)
def REG(pares, ck, sobe=True, latch=None, clr=None, cla=0, pr=None, pra=0, en=None, ena=0, oe=(), inv=False, saida=None, sclr=None):
    oe = tuple(oe); extra = tuple(i for i in (ck, clr, pr, sclr) if i) + (en if isinstance(en, tuple) else (en,) if en else ()) + tuple(i for i, _ in oe)
    enn = en if isinstance(en, tuple) else (en,) if en else ()
    class X(M):
        ent = tuple(x[0] for x in pares) + extra; sai = tuple(q for x in pares for q in x[1:] if q)
        def zera(s): s.q = [None] * len(pares)
        def passo(s, p):
            if latch is not None: ok = p[ck] == latch
            else: ok = s.sobe(p, ck) if sobe else s.desce(p, ck)
            ok = ok and all(p[i] == ena for i in enn)
            if ok: s.q = [p[x[0]] for x in pares] if not (sclr and not p[sclr]) else [0] * len(pares)
            if clr and p[clr] == cla: s.q = [0] * len(pares)
            if pr and p[pr] == pra: s.q = [1] * len(pares)
            on = all(p[i] == a for i, a in oe); r = {}
            for x, q in zip(pares, s.q):
                for k, o in enumerate(x[1:]):
                    if o:
                        z = None if q is None else (not q if (k == 1) != inv else q)
                        r[o] = 'Z' if not on else saida(z) if saida else b(z)
            return r
    return X
# registro de deslocamento generico: f(s,p) -> novo estado (lista q) ou None
def ESTADO(ents, sais, n, f, out):
    class X(M):
        ent = tuple(ents); sai = tuple(sais)
        def zera(s): s.q = [None] * n
        def passo(s, p):
            r = f(s, p)
            if r is not None: s.q = list(r)
            return out(s.q, p)
    return X
def desl(q, x): return [x] + q[:-1]
def liga(l): return {o: k for k, o in enumerate(l)}
# contador: s.n inteiro ou None. f(s,p,n) -> novo n
class CONT(M):
    def zera(s): s.n = None
def CNT(ents, sais, f, out):
    class X(CONT):
        ent = tuple(ents); sai = tuple(sais)
        def passo(s, p): s.n = f(s, p, s.n); return out(s.n, p)
    return X
def bits(n, l): return {o: None if n is None else b(n >> k & 1) for k, o in enumerate(l)}
def num(p, l): return sum(p[i] << k for k, i in enumerate(l))
def mais(n, mod, d=1):
    if n is None or n >= mod: return None
    return (n + d) % mod
# roteiros
def kv(l, x): return {i: x >> k & 1 for k, i in enumerate(l)}
# transceptor: pares (a,b); f(p) -> 'AB','BA','AB+BA'?,None ; vetor de estados
def BUS(pares, ctl, f, inv=False, saida=b, livreZ=True):
    A = [a for a, _ in pares]; BB = [x for _, x in pares]
    class X(M):
        ent = tuple(A + BB) + tuple(ctl); sai = tuple(A + BB); bi = tuple(A + BB)
        def passo(s, p):
            d = f(p); r = {}
            for a, c in pares:
                if d == 'AB': o, i = c, a
                elif d == 'BA': o, i = a, c
                else: r[a] = r[c] = 'Z' if d is None and livreZ else None; continue
                x = p[i]; r[o] = None if x is None else saida((not x) if inv else x); r[i] = None
            return r
    X.lado = lambda p: (A if f(p) == 'AB' else BB if f(p) == 'BA' else ())
    return X
