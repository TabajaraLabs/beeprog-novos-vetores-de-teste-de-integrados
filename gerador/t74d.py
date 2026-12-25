from fab import *
import t74a, t74b, t74c, t4000
from t4000 import U, SEG
from t74b import reg, f178
# ------------------------------------------------ mesmos circuitos, outro numero (pinagem identica)
def igual(novo, base, nota=None, **k):
    c = CIS[base]; kw = dict(clk=c.clk, rot=c.rot, rnd=c.rnd, vmax=c.vmax, bus=c.bus, ctl=c.ctl, sel=c.sel, parado=c.parado, fam=c.fam, ttl=c.ttl, cmos=c.cmos); kw.update(k)
    Chip(novo, c.n, c.mod, c.g, c.v, (nota or c.nota) + (f' (= {base})' if nota is None else ''), **kw)
for a, z in (('74340','74240'),('74341','74241'),('74344','74244'),('74740','74240'),('74741','74241'),('74744','74244'),('74795','74465'),('74796','74466'),('74797','74467'),('74798','74468'),('74363','74373'),('74364','74374'),('741240','74240'),('741244','74244'),('741245','74245'),('741640','74640'),('741645','74645'),
   ('742240','74240'),('742241','74241'),('742244','74244'),('742245','74245'),('742373','74373'),('742374','74374'),('742540','74540'),('742541','74541'),('742827','74827'),('74575','74574') if 0 else ('742645','74645')): igual(a, z)
igual('74247N', '74247') if 0 else None
I = dict(ttl=True, cmos=False, fam='INT')
for a, z in (('8T95','74365'),('8T96','74366'),('8T97','74367'),('8T98','74368'),('DM8095','74365'),('DM8096','74366'),('DM8097','74367'),('DM8098','74368'),('81LS95','74465'),('81LS96','74466'),('81LS97','74467'),('81LS98','74468'),
   ('9300','74195'),('9308','74116'),('9310','74160'),('9316','74161'),('9318','74148'),('9321','74139'),('9322','74157'),('9334','74259'),('9341','74181'),('9342','74182'),('8205','74138'),('3205','74138')): igual(a, z, **I)
igual('40245','74245', **{**U}); 
c14 = dict(ttl=False, cmos=True, fam='74')
porta('74C914', 14, I6, lambda a: not a, b, '6 inversores Schmitt', **c14)
# drivers perifericos duplos de 8 pinos e quadruplos
P2 = ((3,1,2),(5,6,7)); Nd, No, An, Or = nao(E_), nao(OU), E_, OU
for base in ('7545','7546','7547','5545'):
    for d, f, t in (('1',An,'AND'),('2',Nd,'NAND'),('3',Or,'OR'),('4',No,'NOR')):
        porta(('SN' if base[0] == '7' else 'SN')+base+d, 8, P2, f, oc, f'2 drivers {t}, coletor aberto', g=4, v=8, **I)
# ------------------------------------------------ conversores e multiplicadores
G85 = (10,11,12,13,14); Y85 = (1,2,3,4,5,6,7,9)
def f185(p):
    if p[15]: return 255
    v = 2*num(p, G85); return ((v//10) << 3 | (v % 10) >> 1) | 0xC0
C('74185', 16, G85+(15,), {o: (lambda p, k=k: oc(f185(p) >> k & 1)) for k, o in enumerate(Y85)}, 'conversor binario para BCD')
X4, W4 = (5,6,7,4), (3,2,1,15)
for nome, d, t in (('74284',4,'multiplicador 4x4, parte alta'),('74285',0,'multiplicador 4x4, parte baixa')):
    C(nome, 16, X4+W4+(13,14), {o: (lambda p, k=k, d=d: 'Z' if p[13] or p[14] else oc(num(p, X4)*num(p, W4) >> (k+d) & 1)) for k, o in enumerate((12,11,10,9))}, t + ', coletor aberto', sel=(3,2,1,15), rnd=60)
# 354/355/356/357
def m354(reg_, oc_):
    D_ = (8,7,6,5,4,3,2,1)
    class X(M):
        ent = D_+(9,11,12,13,14,15,16,17); sai = (18,19)
        def zera(s): s.q = [None]*11
        def passo(s, p):
            d, a = s.q[:8], s.q[8:]
            if (s.sobe(p, 9) if reg_ else not p[9]): d = [p[i] for i in D_]
            if not p[11]: a = [p[i] for i in (14,13,12)]
            s.q = d+a; on = not p[15] and not p[16] and p[17]
            if not on: return {18: 'Z', 19: 'Z'}
            x = None if None in a else d[a[0]+2*a[1]+4*a[2]]; g = oc if oc_ else b
            return {19: None if x is None else g(x), 18: None if x is None else g(not x)}
    return X
for nome, r_, o_, t in (('74354',0,0,'mux 8x1 com latches, 3-state'),('74355',0,1,'mux 8x1 com latches, coletor aberto'),('74356',1,0,'mux 8x1 com registro, 3-state'),('74357',1,1,'mux 8x1 com registro, coletor aberto')):
    Chip(nome, 20, m354(r_, o_), nota=t, clk={9:'C'} if r_ else {}, rot=lambda r_=r_: [{11:0,15:0,16:0,17:1,9:0}] + [y for pad in (0b10110010,0b01001101) for y in [kv((8,7,6,5,4,3,2,1),pad)] + ([{9:'C'}] if r_ else [{9:1}]) + [kv((8,7,6,5,4,3,2,1),pad^255)] + [kv((14,13,12),k) for k in range(8)] + ([] if r_ else [{9:0}])] + [{11:1},kv((14,13,12),2),{11:0}], rnd=20)
def f179(s, p):
    if not p[1]: return [0]*4
    if s.desce(p, 6): return ([p[4]]+s.q[:3]) if p[13] else [p[i] for i in (3,2,15,14)] if p[10] else s.q
Chip('74179', 16, ESTADO((1,2,3,4,6,10,13,14,15), (5,7,9,11,12), 4, f179, lambda q, p: {**{o: b(x) for o, x in zip((5,7,9,11), q)}, 12: None if q[3] is None else b(not q[3])}), nota='deslocador de 4 bits com clear, carga paralela', clk={6:'C'}, rnd=16)
class M857: pass
# ------------------------------------------------ CMOS com pinagem do databook Motorola DL131
def f4018(s, p):
    if p[15]: return [0]*5
    if p[10]: return [p[i] for i in (2,3,7,9,12)]
    if s.sobe(p, 14): return desl(s.q, p[1])
Chip('4018', 16, ESTADO((1,2,3,7,9,10,12,14,15), (5,4,6,11,13), 5, f4018, lambda q, p: {o: None if x is None else b(not x) for o, x in zip((5,4,6,11,13), q)}), nota='contador Johnson programavel', clk={14:'C'}, rnd=16, **U)
C('4504', 16, (3,5,7,9,11,14,13), {o: (lambda p, i=i: b(p[i])) for o, i in ((2,3),(4,5),(6,7),(10,9),(12,11),(15,14))}, '6 conversores de nivel (VCC = VDD = 5 V)', g=8, v=(1,16), **U)
def c4526(mod):
    def f(s, p, n):
        if s.sobe(p, 6) and not p[4]: n = mais(n, mod, -1)
        elif s.desce(p, 4) and p[6]: n = mais(n, mod, -1)
        if p[3]: n = num(p, (5,11,14,2))
        return 0 if p[10] else n
    return CNT((2,3,4,5,6,10,11,13,14), (7,9,15,1,12), f, lambda n, p: {**bits(n, (7,9,15,1)), 12: None if n is None or p[3] or p[10] else b(n == 0 and p[13])})
for nome, mod, t in (('4522',10,'contador regressivo decada programavel'),('4526',16,'contador regressivo binario programavel')):
    Chip(nome, 16, c4526(mod), nota=t, clk={6:'C'}, rot=lambda mod=mod: [{10:1,13:1,4:0,3:0},{10:0}] + [{6:'C'}]*(mod+2) + [({3:1,**kv((5,11,14,2),5)},'carrega 5'),kv((5,11,14,2),mod-6 if mod == 16 else 2),{3:0}] + [{6:'C'}]*3 + [{4:1},{6:'C'},{4:0},{10:1},{10:0},{13:0},{13:1}], **U)
def fan(p, a, c, o_): return 'x'
C('4551', 16, (1,2,3,6,9,10,11,12,15), {14: lambda p: b(p[1 if p[9] else 15]), 4: lambda p: b(p[3 if p[9] else 2]), 5: lambda p: b(p[10 if p[9] else 6]), 13: lambda p: b(p[12 if p[9] else 11])}, '4 mux analogicos 2x1; VEE em GND', g=(7,8), **U)
class M4562(M):
    ent = (5,12); sai = (10,13,9,1,8,2,6,3)
    def zera(s): s.q = [None]*128
    def passo(s, p):
        if s.sobe(p, 5): s.q = desl(s.q, p[12])
        return {o: b(s.q[16*(k+1)-1]) for k, o in enumerate(s.sai)}
def r4562(): R = random.Random(7); return [{12:R.randint(0,1),5:'C'} for _ in range(260)]
Chip('4562', 14, M4562, nota='deslocador de 128 bits', clk={5:'C'}, rot=r4562, vmax=300, **U)
class M4557(M):
    ent = (1,2,3,4,5,6,7,9,12,13,14,15); sai = (10,11)
    def zera(s): s.q = [None]*64
    def passo(s, p):
        n = num(p, (2,1,15,14,13,12))
        if s.sobe(p, 4) and not p[5] or s.desce(p, 5) and p[4]:
            s.q = desl(s.q, p[7] if p[9] else p[6])
        if p[3]: s.q = [0]*64
        x = s.q[n]; return {10: b(x), 11: None if x is None else b(not x)}
# comprimento so muda com o registro limpo (reset em 1)
Chip('4557', 16, M4557, nota='deslocador de 1 a 64 bits de comprimento variavel', clk={4:'C'}, rot=lambda: [y for n in (0,1,2,4,8,16,32,63) for y in [({3:1,5:0,**kv((2,1,15,14,13,12),n)},f'{n+1} bit(s)'),{3:0},{9:n&1 or n>>2&1,7:1,6:1,4:'C'},{7:n&1 or n>>2&1 and 0,6:0,4:'C'}] + [{7:0,6:0,4:'C'}]*(n+2)] + [{5:1},{7:1,6:1,4:'C'},{5:0}], vmax=400, rnd=1, **U)
M60 = {3:7,4:5,5:4,6:6,7:14,8:13,9:15,11:1,12:2,13:3}
t4000.binr('4060', 16, 11, 12, M60, 'contador de 14 estagios, clock no pino 11; os 4 ultimos so em zero', 600)
Q40 = (15,14,13,12)
def f104(s, p):
    if s.sobe(p, 11): return [[0]*4, [p[2]]+s.q[:3], s.q[1:]+[p[7]], [p[i] for i in (3,4,5,6)]][p[9]+2*p[10]]
Chip('40104', 16, ESTADO((1,2,3,4,5,6,7,9,10,11), Q40, 4, f104, lambda q, p: {o: b(x) if p[1] else 'Z' for o, x in zip(Q40, q)}), nota='deslocador universal de 4 bits, 3-state', clk={11:'K'}, rnd=16, **U)
def cnt7(nome, sai7, t, tipo):
    lt = tipo == 33
    class X(M):
        ent = (1,2,3,14,15) if lt else (1,2,3,15); sai = tuple(sai7)+(5,4)+(() if lt else (14,))
        def zera(s): s.n = None
        def passo(s, p):
            if s.sobe(p, 1) and not p[2]: s.n = mais(s.n, 10)
            if s.desce(p, 2) and p[1]: s.n = mais(s.n, 10)
            if p[15]: s.n = 0
            n = s.n; r = {5: None if n is None else b(n < 5)}
            ap = lt and not p[3] and n == 0
            for c, o in zip('abcdefg', sai7):
                r[o] = 'H' if lt and p[14] else ('L' if not lt and not p[3] else None if n is None else b(not ap and c in {**SEG, 6:'acdefg', 9:'abcdfg'}[n]))
            if lt: r[4] = None if n is None else b(not ap)
            else: r[4] = b(p[3]); r[14] = None if n is None else b(n != 2)
            return r
    Chip(nome, 16, X, nota=t, clk={1:'C'}, rot=lambda: [{15:1,2:0,3:1,**({14:0} if lt else {})},{15:0}] + [{1:'C'}]*12 + [{2:1},{1:'C'},{2:0},{15:1},{3:0},{3:1},{15:0}] + ([{14:1},{14:0}] if lt else []), **U)
cnt7('4026', (10,12,13,9,11,6,7), 'contador decada com saida para 7 segmentos', 26); cnt7('4033', (10,12,13,9,11,6,7), 'contador decada com saida para 7 segmentos, apaga zeros', 33)
C('4097', 24, tuple(range(2,10))+(10,11,13,14)+(15,16,18,19,20,21,22,23), {1: lambda p: 'Z' if p[13] else b(p[9-num(p,(10,11,14))]), 17: lambda p: 'Z' if p[13] else b(p[(23,22,21,20,19,18,16,15)[num(p,(10,11,14))]])}, '2 mux analogicos 8x1', sel=(10,11,14,13), **U)

HC = {'4002','4015','4016','4017','4020','4024','4040','4049','4050','4051','4052','4053','4060','4066','4067','4075','4094','4511','4514','4515','4518','4520','4543'}
for k in sorted(HC): igual('74'+k, k, fam='74', ttl=False)
