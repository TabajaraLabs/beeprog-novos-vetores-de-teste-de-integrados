from fab import *
AND, OR = E_, OU
NAND, NOR = nao(E_), nao(OU)
XOR = lambda a, c: a != c
XNOR = lambda a, c: a == c
# ---------------------------------------------------------------- portas
for nome, l, f, s, t in (
 ('7400',S,NAND,b,'4 NAND de 2'),('7401',N,NAND,oc,'4 NAND de 2, coletor aberto'),('7402',N,NOR,b,'4 NOR de 2'),('7403',S,NAND,oc,'4 NAND de 2, coletor aberto'),
 ('7408',S,AND,b,'4 AND de 2'),('7409',S,AND,oc,'4 AND de 2, coletor aberto'),('7410',T3,NAND,b,'3 NAND de 3'),('7411',T3,AND,b,'3 AND de 3'),
 ('7412',T3,NAND,oc,'3 NAND de 3, coletor aberto'),('7415',T3,AND,oc,'3 AND de 3, coletor aberto'),('7413',Q2,NAND,b,'2 NAND de 4, Schmitt'),('7418',Q2,NAND,b,'2 NAND de 4, Schmitt'),
 ('7420',Q2,NAND,b,'2 NAND de 4'),('7421',Q2,AND,b,'2 AND de 4'),('7422',Q2,NAND,oc,'2 NAND de 4, coletor aberto'),('7424',S,NAND,b,'4 NAND de 2, Schmitt'),
 ('7426',S,NAND,oc,'4 NAND de 2, coletor aberto de 15 V'),('7427',T3,NOR,b,'3 NOR de 3'),('7428',N,NOR,b,'4 NOR de 2, buffer'),('7432',S,OR,b,'4 OR de 2'),
 ('7433',N,NOR,oc,'4 NOR de 2, buffer coletor aberto'),('7436',S,NOR,b,'4 NOR de 2'),('7437',S,NAND,b,'4 NAND de 2, buffer'),('7438',S,NAND,oc,'4 NAND de 2, buffer coletor aberto'),
 ('7439',N,NAND,oc,'4 NAND de 2, buffer coletor aberto'),('7440',Q2,NAND,b,'2 NAND de 4, buffer'),('7486',S,XOR,b,'4 XOR de 2'),('74386',K4,XOR,b,'4 XOR de 2'),
 ('74128',N,NOR,b,'4 NOR de 2, driver de linha'),('74132',S,NAND,b,'4 NAND de 2, Schmitt'),('74136',S,XOR,oc,'4 XOR de 2, coletor aberto'),('74140',Q2,NAND,b,'2 NAND de 4, driver de 50 ohms'),
 ('74266',K4,XNOR,oc,'4 XNOR de 2, coletor aberto'),('747266',K4,XNOR,b,'4 XNOR de 2, saida totem-pole'),
 ('747001',S,AND,b,'4 AND de 2, Schmitt'),('747002',S,NOR,b,'4 NOR de 2, Schmitt, pinagem do 7400'),('747032',S,OR,b,'4 OR de 2, Schmitt'),
 ('741000',S,NAND,b,'4 NAND de 2, buffer'),('741002',N,NOR,b,'4 NOR de 2, buffer'),('741003',S,NAND,oc,'4 NAND de 2, buffer coletor aberto'),('741008',S,AND,b,'4 AND de 2, buffer'),
 ('741010',T3,NAND,b,'3 NAND de 3, buffer'),('741011',T3,AND,b,'3 AND de 3, buffer'),('741020',Q2,NAND,b,'2 NAND de 4, buffer'),('741032',S,OR,b,'4 OR de 2, buffer')):
    porta(nome, 14, l, f, s, t)
for nome, f, s, t in (('7404',lambda a: not a,b,'6 inversores'),('7405',lambda a: not a,oc,'6 inversores, coletor aberto'),('7406',lambda a: not a,oc,'6 inversores, coletor aberto de 30 V'),
 ('7407',lambda a: a,oc,'6 buffers, coletor aberto de 30 V'),('7414',lambda a: not a,b,'6 inversores Schmitt'),('7416',lambda a: not a,oc,'6 inversores, coletor aberto de 15 V'),
 ('7417',lambda a: a,oc,'6 buffers, coletor aberto de 15 V'),('7419',lambda a: not a,b,'6 inversores Schmitt'),('7434',lambda a: a,b,'6 buffers'),('7435',lambda a: a,oc,'6 buffers, coletor aberto'),
 ('741004',lambda a: not a,b,'6 inversores, driver'),('741005',lambda a: not a,oc,'6 inversores, driver coletor aberto'),('741034',lambda a: a,b,'6 buffers, driver'),('741035',lambda a: a,oc,'6 buffers, driver coletor aberto')):
    porta(nome, 14, I6, f, s, t)
for nome, f, s, t in (('74804',NAND,b,'6 NAND de 2, driver'),('74805',NOR,b,'6 NOR de 2, driver'),('74808',AND,b,'6 AND de 2, driver'),('74832',OR,b,'6 OR de 2, driver')): porta(nome, 20, B18, f, s, t)
porta('7430', 14, ((8,1,2,3,4,5,6,11,12),), NAND, nota='NAND de 8')
porta('74133', 16, ((9,1,2,3,4,5,6,7,10,11,12,13,14,15),), NAND, nota='NAND de 13')
C('74134', 16, (1,2,3,4,5,6,7,10,11,12,13,14,15), {9: lambda p: ts(not all(p[i] for i in (1,2,3,4,5,6,7,10,11,12,13,14)), not p[15])}, 'NAND de 12, 3-state')
porta('74260', 14, ((5,1,2,3,12,13),(6,4,8,9,10,11)), NOR, nota='2 NOR de 5')
C('7425', 14, (1,2,3,4,5,9,10,11,12,13), {6: lambda p: b(not ((p[1] or p[2] or p[4] or p[5]) and p[3])), 8: lambda p: b(not ((p[9] or p[10] or p[12] or p[13]) and p[11]))}, '2 NOR de 4 com strobe')
def aoi(nome, n, y, grupos, s=b, t='', **k): C(nome, n, [i for g in grupos for i in g], {y: lambda p: s(not any(all(p[i] for i in g) for g in grupos))}, t, **k)
for nm in ('7450','7451'):
    C(nm, 14, (1,2,3,4,5,9,10,13), {8: lambda p: b(not (p[1] and p[13] or p[9] and p[10])), 6: lambda p: b(not (p[2] and p[3] or p[4] and p[5]))}, '2 AND-OR-INV 2x2 (TTL e S' + (', sem usar o expansor)' if nm == '7450' else ')'))
C('7451_LS', 14, (1,2,3,4,5,9,10,11,12,13), {8: lambda p: b(not (p[1] and p[12] and p[13] or p[9] and p[10] and p[11])), 6: lambda p: b(not (p[2] and p[3] or p[4] and p[5]))}, 'AND-OR-INV 2x3 e 2x2 (LS, F, HC)')
aoi('7454', 14, 8, ((1,13),(2,3),(4,5),(9,10)), t='AND-OR-INV 4x2 (TTL)')
aoi('7454_LS', 14, 6, ((1,2),(3,4,5),(9,10,11),(12,13)), t='AND-OR-INV 2-3-3-2 (LS)')
aoi('7455', 14, 8, ((1,2,3,4),(10,11,12,13)), t='AND-OR-INV 2x4 (LS)')
aoi('7464', 14, 8, ((1,11,12,13),(2,3),(4,5,6),(9,10)), t='AND-OR-INV 4-2-3-2'); aoi('7465', 14, 8, ((1,11,12,13),(2,3),(4,5,6),(9,10)), oc, 'AND-OR-INV 4-2-3-2, coletor aberto')
# ---------------------------------------------------------------- buffers
for nome, a, t in (('74125',0,'4 buffers 3-state, /OE'),('74126',1,'4 buffers 3-state, OE'),('74425',0,'4 buffers 3-state, /OE'),('74426',1,'4 buffers 3-state, OE')):
    porta(nome, 14, ((3,2,1),(6,5,4),(8,9,10),(11,12,13)), lambda x, g, a=a: ts(x, g == a), lambda r: r, t)
G4 = ((18,2,1),(16,4,1),(14,6,1),(12,8,1),(9,11,19),(7,13,19),(5,15,19),(3,17,19))
for nome, inv, a2, sd, t in (('74240',1,0,0,'8 buffers inversores 3-state'),('74241',0,1,0,'8 buffers 3-state, 2G ativo alto'),('74244',0,0,0,'8 buffers 3-state'),
   ('74230',None,0,0,'8 buffers 3-state: 4 inversores + 4 diretos'),('74231',1,1,0,'8 buffers inversores 3-state, 2G ativo alto'),
   ('74756',1,0,1,'8 buffers inversores, coletor aberto'),('74757',0,1,1,'8 buffers, coletor aberto, 2G ativo alto'),('74760',0,0,1,'8 buffers, coletor aberto'),('74763',1,1,1,'8 buffers inversores, coletor aberto, 2G ativo alto'),('74762',None,0,1,'8 buffers, coletor aberto: 4 inversores + 4 diretos')):
    tab = {}
    for o, i, g in G4:
        at = a2 if g == 19 else 0; iv = inv if inv is not None else (g == 1)
        tab[o] = lambda p, i=i, g=g, at=at, iv=iv, sd=sd: (oc if sd else b)(p[i] != iv) if p[g] == at else 'Z'
    C(nome, 20, [i for _, i, _ in G4] + [1, 19], tab, t)
for nome, inv, t in (('74540',1,'8 buffers inversores 3-state'),('74541',0,'8 buffers 3-state')):
    C(nome, 20, range(1, 10) if 0 else (1,2,3,4,5,6,7,8,9,19), {20-i: (lambda p, i=i, inv=inv: ts(p[i] != inv, not p[1] and not p[19])) for i in range(2, 10)}, t)
H6 = ((3,2),(5,4),(7,6),(9,10),(11,12),(13,14))
for nome, inv, t in (('74365',0,'6 buffers 3-state, 2 /OE'),('74366',1,'6 inversores 3-state, 2 /OE')): C(nome, 16, (1,15,2,4,6,10,12,14), {o: (lambda p, i=i, inv=inv: ts(p[i] != inv, not p[1] and not p[15])) for o, i in H6}, t)
for nome, inv, t in (('74367',0,'6 buffers 3-state, 4+2'),('74368',1,'6 inversores 3-state, 4+2')): C(nome, 16, (1,15,2,4,6,10,12,14), {o: (lambda p, i=i, inv=inv, g=(15 if o > 10 else 1): ts(p[i] != inv, not p[g])) for o, i in H6}, t)
P8 = tuple((2*k+3, 2*k+2) for k in range(4)) + tuple((2*k+11, 2*k+12) for k in range(4))
for nome, inv, t in (('74465',0,'8 buffers 3-state, 2 /OE'),('74466',1,'8 inversores 3-state, 2 /OE')): C(nome, 20, [1,19]+[i for _, i in P8], {o: (lambda p, i=i, inv=inv: ts(p[i] != inv, not p[1] and not p[19])) for o, i in P8}, t)
for nome, inv, t in (('74467',0,'8 buffers 3-state, 4+4'),('74468',1,'8 inversores 3-state, 4+4')): C(nome, 20, [1,19]+[i for _, i in P8], {o: (lambda p, i=i, inv=inv, g=(1 if o < 10 else 19): ts(p[i] != inv, not p[g])) for o, i in P8}, t)
for nome, inv, t in (('74827',0,'10 buffers 3-state'),('74828',1,'10 inversores 3-state')): C(nome, 24, tuple(range(1,12))+(13,), {25-i: (lambda p, i=i, inv=inv: ts(p[i] != inv, not p[1] and not p[13])) for i in range(2, 12)}, t)
# ---------------------------------------------------------------- decodificadores
O10 = (1,2,3,4,5,6,7,9,10,11); D42 = (15,14,13,12)
def dec10(nome, conv, s, t): C(nome, 16, D42, {o: (lambda p, k=k: s(conv(num(p, D42)) != k)) for k, o in enumerate(O10)}, t)
dec10('7442', lambda x: x, b, 'BCD para decimal'); dec10('7443', lambda x: x - 3, b, 'excesso-3 para decimal')
GRAY3 = {2:0,6:1,7:2,5:3,4:4,12:5,13:6,15:7,14:8,10:9}
dec10('7444', lambda x: GRAY3.get(x, -1), b, 'Gray excesso-3 para decimal'); dec10('7445', lambda x: x, oc, 'BCD para decimal, coletor aberto de 30 V'); dec10('74145', lambda x: x, oc, 'BCD para decimal, coletor aberto de 15 V')
C('74141', 16, (3,6,7,4), {o: (lambda p, k=k: oc(num(p, (3,6,7,4)) != k)) for o, k in ((16,0),(15,1),(8,2),(9,3),(13,4),(14,5),(11,6),(10,7),(1,8),(2,9))}, 'BCD para decimal, driver Nixie', g=12, v=5)
O8 = (15,14,13,12,11,10,9,7)
C('74138', 16, (1,2,3,4,5,6), {o: (lambda p, k=k: b(not (p[6] and not p[4] and not p[5] and num(p,(1,2,3)) == k))) for k, o in enumerate(O8)}, 'decodificador 3x8')
C('74238', 16, (1,2,3,4,5,6), {o: (lambda p, k=k: b(p[6] and not p[4] and not p[5] and num(p,(1,2,3)) == k)) for k, o in enumerate(O8)}, 'decodificador 3x8, saida alta')
def L137(inv):
    def f(s, p):
        if not p[4]: return [p[1], p[2], p[3]]
    def out(q, p):
        en = p[6] and not p[5]
        if not en: return {o: b(bool(inv)) for o in O8}
        if None in q: return {o: None for o in O8}
        n = q[0]+2*q[1]+4*q[2]; return {o: b((n == k) != inv) for k, o in enumerate(O8)}
    return ESTADO((1,2,3,4,5,6), O8, 3, f, out)
R137 = lambda: [dict(p4=0) and {4:0,5:0,6:1,1:x&1,2:x>>1&1,3:x>>2&1} for x in range(8)] + [{4:1},{1:0,2:1,3:0},{4:0}] + [{6:0},{6:1,5:1},{5:0}]
Chip('74137', 16, L137(1), nota='decodificador 3x8 com latch', rot=R137); Chip('74237', 16, L137(0), nota='decodificador 3x8 com latch, saida alta', rot=R137)
for nome, at, t in (('74139',1,'2 decodificadores 2x4'),('74239',0,'2 decodificadores 2x4, saida alta')):
    C(nome, 16, (1,2,3,15,14,13), {**{4+k: (lambda p, k=k, at=at: b((not p[1] and num(p,(2,3)) == k) != at)) for k in range(4)}, **{12-k: (lambda p, k=k, at=at: b((not p[15] and num(p,(14,13)) == k) != at)) for k in range(4)}}, t)
for nome, s, t in (('74155',b,'2 decodificadores 2x4'),('74156',oc,'2 decodificadores 2x4, coletor aberto')):
    C(nome, 16, (1,2,3,13,14,15), {**{7-k: (lambda p, k=k, s=s: s(not (p[1] and not p[2] and num(p,(13,3)) == k))) for k in range(4)}, **{9+k: (lambda p, k=k, s=s: s(not (not p[15] and not p[14] and num(p,(13,3)) == k))) for k in range(4)}}, t)
O16 = (1,2,3,4,5,6,7,8,9,10,11,13,14,15,16,17)
for nome, s, t in (('74154',b,'decodificador 4x16'),('74159',oc,'decodificador 4x16, coletor aberto')): C(nome, 24, (18,19,20,21,22,23), {o: (lambda p, k=k, s=s: s(not (not p[18] and not p[19] and num(p,(23,22,21,20)) == k))) for k, o in enumerate(O16)}, t)
# 7 segmentos: tabela da familia 46/47/48 (6 e 9 sem cauda) e 246..249 (com cauda)
def seg7(cauda):
    base = {0:'abcdef',1:'bc',2:'abdeg',3:'abcdg',4:'bcfg',5:'acdfg',6:'cdefg',7:'abc',8:'abcdefg',9:'abcfg',10:'deg',11:'cdg',12:'bfg',13:'adfg',14:'defg',15:''}
    if cauda: base[6] = 'acdefg'; base[9] = 'abcdfg'
    return base
def S7(n, segs, dado, lt, birbo, rbi, alto, s, cauda):
    T = seg7(cauda)
    class X(M):
        ent = tuple(dado) + tuple(i for i in (lt, rbi, birbo) if i); sai = tuple(segs) + ((birbo,) if rbi else ()); bi = (birbo,) if rbi else ()
        def passo(s_, p):
            x = num(p, dado); r = {}
            L = lt and not p[lt]; bi_ = p[birbo] == 0
            rb = rbi and not L and not p[rbi] and x == 0
            for c, o in zip('abcdefg', segs):
                on = False if bi_ or (rb and not L) else True if L else c in T[x]
                r[o] = s(on == alto) if rb or p[birbo] is not None else None
            if rbi: r[birbo] = 'L' if rb and p[birbo] != 0 else None      # em alto so ha um pull-up interno: nao conferir
            return r
    return X
SG = (13,12,11,10,9,15,14)
def rot7():
    o = [{3:1,5:1,4:'.',7:1,1:0,2:0,6:0}] + [{3:1,5:1,4:1,7:x&1,1:x>>1&1,2:x>>2&1,6:x>>3} for x in range(16)] + [({7:0,1:0,2:0,6:0},'zero aceso'),({4:'.'},''),({5:0},'/RBI=0 com zero: apaga, /RBO=L')]
    o += [({5:1},''),({4:1},''),({7:1},''),({5:0},'com 1 o /RBI nao apaga'),({3:0},'/LT=0: tudo aceso'),({7:0},''),({7:1},''),({3:1},''),({5:1},''),({7:0,2:1,1:0},'')]
    o += [({4:0},'/BI=0: apaga'),({4:0,3:0},'/BI vence /LT'),({3:1},''),({4:1},'')]; return o
for nome, alto, s, cd, t in (('7446',0,oc,0,'BCD para 7 segmentos, coletor aberto de 30 V'),('7447',0,oc,0,'BCD para 7 segmentos, coletor aberto de 15 V'),('7448',1,b,0,'BCD para 7 segmentos, saida alta com pull-up'),
   ('74246',0,oc,1,'como o 7446, 6 e 9 com cauda'),('74247',0,oc,1,'como o 7447, 6 e 9 com cauda'),('74248',1,b,1,'como o 7448, 6 e 9 com cauda'),('74249',1,oc,1,'BCD para 7 segmentos, coletor aberto, saida alta'),('74347',0,oc,0,'como o 7447, 7 V')):
    X = S7(16, SG, (7,1,2,6), 3, 4, 5, alto, s, cd)
    Chip(nome, 16, X, nota=t, rot=rot7, parado={3:1,5:1}, bus=lambda p: (), ctl=())
C('7449', 14, (5,1,2,4,3), {o: (lambda p, c=c: oc(p[3] and c in seg7(0)[num(p,(5,1,2,4))])) for c, o in zip('abcdefg', (11,10,9,8,6,13,12))}, 'BCD para 7 segmentos, coletor aberto, saida alta')
# ---------------------------------------------------------------- multiplexadores
D8 = (4,3,2,1,15,14,13,12); A8 = (11,10,9)
for nome, z, t in (('74151',0,'mux 8x1'),('74251',1,'mux 8x1, 3-state')):
    C(nome, 16, D8+A8+(7,), {5: lambda p, z=z: ('Z' if z else 'L') if p[7] else b(p[D8[num(p,A8)]]), 6: lambda p, z=z: ('Z' if z else 'H') if p[7] else b(not p[D8[num(p,A8)]])}, t, sel=(11,10,9,7))
D52 = (5,4,3,2,1,13,12,11)
C('74152', 14, D52+(10,9,8), {6: lambda p: b(not p[D52[num(p,(10,9,8))]])}, 'mux 8x1, saida invertida', sel=(10,9,8))
D50 = (8,7,6,5,4,3,2,1,23,22,21,20,19,18,17,16)
C('74150', 24, D50+(15,14,13,11,9), {10: lambda p: b(p[9] or not p[D50[num(p,(15,14,13,11))]])}, 'mux 16x1, saida invertida', sel=(15,14,13,11,9))
M4 = ((7,1,(6,5,4,3)),(9,15,(10,11,12,13)))
for nome, z, inv, t in (('74153',0,0,'2 mux 4x1'),('74253',1,0,'2 mux 4x1, 3-state'),('74352',0,1,'2 mux 4x1, saida invertida'),('74353',1,1,'2 mux 4x1, invertida, 3-state')):
    C(nome, 16, (1,15,14,2,3,4,5,6,10,11,12,13), {y: (lambda p, g=g, d=d, z=z, inv=inv: ('Z' if z else b(inv)) if p[g] else b(p[d[num(p,(14,2))]] != inv)) for y, g, d in M4}, t, sel=(14,2,1,15))
M2 = ((4,2,3),(7,5,6),(9,11,10),(12,14,13))
for nome, z, inv, t in (('74157',0,0,'4 mux 2x1'),('74158',0,1,'4 mux 2x1, saida invertida'),('74257',1,0,'4 mux 2x1, 3-state'),('74258',1,1,'4 mux 2x1, invertida, 3-state')):
    C(nome, 16, (1,15,2,3,5,6,10,11,13,14), {y: (lambda p, a=a, c=c, z=z, inv=inv: ('Z' if z else b(inv)) if p[15] else b(p[c if p[1] else a] != inv)) for y, a, c in M2}, t, sel=(1,15))
for nome, i98, t in (('74298',1,'4 mux 2x1 com registro (descida)'),('74399',0,'4 mux 2x1 com registro (subida)')):
    if i98: L = ((15,3,2),(14,4,1),(13,9,5),(12,7,6)); ck, ws = 11, 10
    else: L = ((2,3,4),(7,6,5),(10,11,12),(15,14,13)); ck, ws = 9, 1
    def f(s, p, L=L, ck=ck, ws=ws, i98=i98):
        if (s.desce if i98 else s.sobe)(p, ck): return [p[y if p[ws] else x] for _, x, y in L]
    Chip(nome, 16, ESTADO([ck, ws]+[i for g in L for i in g[1:]], [g[0] for g in L], 4, f, lambda q, p, L=L: {g[0]: b(x) for g, x in zip(L, q)}), nota=t, clk={ck:'C'})
L398 = ((2,3,4,5),(9,8,7,6),(12,13,14,15),(19,18,17,16))   # Q, /Q, 1D(?), 2D
# ---------------------------------------------------------------- codificadores
def c147(p):
    L = (11,12,13,1,2,3,4,5,10); n = 0
    for k, i in enumerate(L, 1):
        if not p[i]: n = k
    return n
C('74147', 16, (11,12,13,1,2,3,4,5,10), {o: (lambda p, k=k: b(not c147(p) >> k & 1)) for k, o in enumerate((9,7,6,14))}, 'codificador de prioridade 10x4', rnd=40)
E148 = (10,11,12,13,1,2,3,4)
def c148(p):
    if p[5]: return None
    n = -1
    for k, i in enumerate(E148):
        if not p[i]: n = k
    return n
for nome, z, t in (('74148',0,'codificador de prioridade 8x3'),('74348',1,'codificador de prioridade 8x3, 3-state')):
    C(nome, 16, E148+(5,), {**{o: (lambda p, k=k, z=z: (lambda n: ('Z' if z else 'H') if n is None or n < 0 else b(not n >> k & 1))(c148(p))) for k, o in enumerate((9,7,6))},
       14: lambda p: b(c148(p) in (None, -1)), 15: lambda p: b(c148(p) != -1)}, t, rnd=40)
# ---------------------------------------------------------------- aritmetica
def soma(nome, A_, B_, c0, S_, co, t, n=16, **k):
    f = lambda p: num(p, A_) + num(p, B_) + p[c0]
    C(nome, n, tuple(A_)+tuple(B_)+(c0,), {**{o: (lambda p, j=j: b(f(p) >> j & 1)) for j, o in enumerate(S_)}, co: lambda p: b(f(p) >> len(S_) & 1)}, t, rnd=50, **k)
soma('7483', (10,8,3,1), (11,7,4,16), 13, (9,6,2,15), 14, 'somador de 4 bits', g=12, v=5); soma('74283', (5,3,14,12), (6,2,15,11), 7, (4,1,13,10), 9, 'somador de 4 bits'); soma('7482', (2,14), (3,13), 5, (1,12), 10, 'somador de 2 bits', n=14, g=11, v=4)
C('74183', 14, (1,3,4,11,12,13), {5: lambda p: b(p[1]+p[3]+p[4] > 1), 6: lambda p: b((p[1]+p[3]+p[4]) & 1), 10: lambda p: b(p[11]+p[12]+p[13] > 1), 8: lambda p: b((p[11]+p[12]+p[13]) & 1)}, '2 somadores completos')
def cmp4(A_, B_, l, e, g):                               # (O>, O=, O<)
    def f(p):
        a, c = num(p, A_), num(p, B_)
        if a != c: return (a > c, 0, a < c)
        if p[e]: return (0, 1, 0)
        return (not p[l], 0, not p[g])
    return f
f85 = cmp4((10,12,13,15), (9,11,14,1), 2, 3, 4)
C('7485', 16, (1,2,3,4,9,10,11,12,13,14,15), {5: lambda p: b(f85(p)[0]), 6: lambda p: b(f85(p)[1]), 7: lambda p: b(f85(p)[2])}, 'comparador de 4 bits', rnd=1, rot=None)
F9 = (8,9,10,11,12,13,1,2,4)
C('74280', 14, F9, {5: lambda p: b(sum(p[i] for i in F9) % 2 == 0), 6: lambda p: b(sum(p[i] for i in F9) % 2)}, 'paridade de 9 bits')
def f180(p):
    im = sum(p[i] for i in (8,9,10,11,12,13,1,2)) % 2; e, o = p[3], p[4]
    return (e if not im else o, o if not im else e) if e != o else (not e, not e)
C('74180', 14, (1,2,3,4,8,9,10,11,12,13), {5: lambda p: b(f180(p)[0]), 6: lambda p: b(f180(p)[1])}, 'paridade de 8 bits', rnd=30, sel=(3,4))
def u181(p):
    A_ = num(p, (2,23,21,19)); B_ = num(p, (1,22,20,18)); S0, S1, S2, S3 = p[6], p[5], p[4], p[3]; g = []; pr = []
    for k in range(4):
        a, c = A_ >> k & 1, B_ >> k & 1
        pr.append(not (a or (c and S0) or (not c and S1))); g.append(not ((a and not c and S2) or (a and c and S3)))
    # pr[k]/g[k] = saidas internas (NOR/AND-NOR) do esquema; soma = pr xor g, vai-um calculado abaixo
    cn = p[7]; f = []; c = cn
    ci = [cn]
    for k in range(4): ci.append(int((not g[k]) or ((not pr[k]) and ci[-1])) )
    return pr, g, ci
def f181(p):
    # logica positiva de operacao: entradas/saidas ativas em ALTO, /Cn no pino 7 (tabela 2 do datasheet)
    pr, g, _ = u181(p); r = {}
    # nivel eletrico: x = (A or B.S0 or /B.S1), y = (A./B.S2 or A.B.S3); F = x xor y xor (vai-um) com Cn=H sem vai-um
    x = [not v for v in pr]; y = [not v for v in g]; c = [not p[7]]
    for k in range(4): c.append(bool(y[k] or (x[k] and c[-1])))
    for k, o in enumerate((9,10,11,13)): r[o] = b((x[k] != y[k]) != (True if p[8] else c[k]) )
    F = [r[o] == 'H' for o in (9,10,11,13)]
    r[14] = 'Z' if all(F) else 'L'; r[16] = b(not c[4])
    r[15] = b(not all(x)); r[17] = b(not (y[3] or x[3] and y[2] or x[3] and x[2] and y[1] or x[3] and x[2] and x[1] and y[0]))
    return r
C('74181', 24, (1,2,3,4,5,6,7,8,18,19,20,21,22,23), {o: (lambda p, o=o: f181(p)[o]) for o in (9,10,11,13,14,15,16,17)}, 'ULA de 4 bits', sel=(6,5,4,3,8,7), rnd=30)
C('74182', 16, (1,2,3,4,5,6,13,14,15), {12: lambda p: b(not p[3] or not p[4] and p[13]), 11: lambda p: b(not p[1] or not p[2] and (not p[3] or not p[4] and p[13])),
   9: lambda p: b(not p[14] or not p[15] and (not p[1] or not p[2] and (not p[3] or not p[4] and p[13]))),
   10: lambda p: b(not (not p[5] or not p[6] and (not p[14] or not p[15] and (not p[1] or not p[2] and not p[3])))), 7: lambda p: b(p[6] or p[15] or p[2] or p[4])}, 'gerador de vai-um antecipado', rnd=60)
def f381(p):
    A_ = num(p, (3,1,19,17)); B_ = num(p, (4,2,18,16)); s = num(p, (5,6,7)); c = p[15]; pg = None
    if s in (1,2,3):
        x, y = (15-A_, B_) if s == 1 else (A_, 15-B_) if s == 2 else (A_, B_)
        t = x + y + c; P = (x | y) == 15; G = x + y > 15; t3 = (x & 7) + (y & 7) + c
        return t & 15, P, G, t >> 4, (t >> 4) ^ (t3 >> 3)
    return {0:0,4:A_^B_,5:A_|B_,6:A_&B_,7:15}[s], None, None, None, None
Z381 = (8,9,11,12); I381 = (1,2,3,4,5,6,7,15,16,17,18,19)
C('74381', 20, I381, {**{o: (lambda p, k=k: b(f381(p)[0] >> k & 1)) for k, o in enumerate(Z381)}, 14: lambda p: (lambda r: None if r[1] is None or r[2] else b(not r[1]))(f381(p)), 13: lambda p: (lambda r: None if r[2] is None else b(not r[2]))(f381(p))}, 'ULA de 4 bits, G e P', sel=(5,6,7,15), rnd=40)
C('74382', 20, I381, {**{o: (lambda p, k=k: b(f381(p)[0] >> k & 1)) for k, o in enumerate(Z381)}, 14: lambda p: b(f381(p)[3]), 13: lambda p: b(f381(p)[4])}, 'ULA de 4 bits, vai-um e overflow', sel=(5,6,7,15), rnd=40)
# comparadores de 8 bits
PQ = ((2,3),(4,5),(6,7),(8,9),(11,12),(13,14),(15,16),(17,18)); PQe = tuple(i for g in PQ for i in g)
for nome, inv, s, t in (('74688',1,b,'comparador de 8 bits, /P=Q'),('74521',1,b,'comparador de 8 bits, /P=Q'),('74689',1,oc,'comparador de 8 bits, /P=Q, coletor aberto'),('74522',1,oc,'comparador de 8 bits, /P=Q, coletor aberto'),('74520',1,b,'comparador de 8 bits, /P=Q, pull-up nas entradas Q'),('74518',0,oc,'comparador de 8 bits, P=Q, coletor aberto, pull-up nas entradas Q'),('74519',0,oc,'comparador de 8 bits, P=Q, coletor aberto')):
    C(nome, 20, (1,)+PQe, {19: lambda p, inv=inv, s=s: s((not p[1] and all(p[a] == p[c] for a, c in PQ)) != inv)}, t)
for nome, s, t in (('74682',b,'comparador de 8 bits, pull-up nas entradas Q'),('74683',oc,'comparador de 8 bits, coletor aberto'),('74684',b,'comparador de 8 bits'),('74685',oc,'comparador de 8 bits, coletor aberto')):
    C(nome, 20, PQe, {19: lambda p, s=s: s(any(p[a] != p[c] for a, c in PQ)), 1: lambda p, s=s: s(not num(p, [a for a, _ in PQ]) > num(p, [c for _, c in PQ]))}, t, rnd=40)
