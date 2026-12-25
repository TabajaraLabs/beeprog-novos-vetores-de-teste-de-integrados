import sys, os, json, re, collections, ve, t74d, tmpu, tintel, t65, tzcpu, conf
from motor import *
S = sys.argv[1]; V = 'v105'; os.makedirs(S+'/vetores', exist_ok=True); os.makedirs(S+'/arquivao', exist_ok=True)
for c in CIS.values(): Gera(c).faz()
_,m1,e = conf.confere(conf.ELN,'Elnec',False); _,m2,r = conf.confere(conf.RCT,'RCT',False)
chave = lambda n: (int(re.search(r'\d+', n).group()), n)
g74 = sorted((c for c in CIS.values() if c.fam == '74'), key=lambda c: chave(c.nome)); g4 = sorted((c for c in CIS.values() if c.fam == '4000'), key=lambda c: chave(c.nome)); gi = [c for c in CIS.values() if c.fam == 'INT']; gm = [c for c in CIS.values() if c.fam == 'MPU']; gx = [c for c in CIS.values() if c.fam in ('MPUX','INTELX','65X')]; gz = [c for c in CIS.values() if c.fam == 'Z80']; gzx = [c for c in CIS.values() if c.fam == 'Z80X']; gn = [c for c in CIS.values() if c.fam == 'INTEL']; g6 = [c for c in CIS.values() if c.fam == '65']; gd = [c for c in CIS.values() if c.fam == 'DISP']
t = [c for c in g74 if c.ttl]; h = [c for c in g74 if c.cmos]
def corta(l): k = (len(l)+1)//2; return l[:k], l[k:]
asc = lambda s: s
def lib(nome, tit, comp, icc, l):
    assert len(l) <= 200, (nome, len(l))
    o = f'''; {tit}
; (c) 2026 Tabajara Labs - licenca CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
; Vetores originais, gerados por simulacao de falhas a partir de modelos funcionais
; Gerador: gerador_livre_v1.05 - 25/12/2026
; Situacao: SIMULADO. Ainda nao testado no BeeProg+ com CI real.
name          = {nome}
type          = vector
vcc           = 5000 mV
icc           = {icc} mA
compatibility = {comp}

'''
    for c in l:
        o += f'.{c.nome} {c.n} ; {c.nota}\n' + '\n'.join(x + (f' ; {k}' if k else '') for x, k in zip(c.linhas, c.com)) + '\n\n'
    o.encode('ascii'); fn = f'{S}/vetores/{nome}'; open(fn, 'w', newline='').write(o.replace('\n', '\r\n'))
    cab, cis = ve.le(fn); er = ve.confere(cab, cis, fn); mau = 0
    for ci in cis:
        m = CIS[ci['nome']].mod
        for x in (0, 1):
            z = ve.roda(ci, m, x)
            if z: mau += 1; print('  FALHA', ci['nome'], x, z[:3])
        for od in ('dir','sorte'):
            z = ve.roda(ci, m, 0, od, None, random.Random(3))
            if z: mau += 1; print('  ORDEM', ci['nome'], od, z[:3])
    print(nome, len(cis), 'CIs', sum(len(c['vet']) for c in cis), 'vetores; formato', er[:5], 'falhas', mau)
a, z = corta(t); lib(f'tab_livre_ttl1_{V}.lib', 'Serie 74, entradas TTL (LS, ALS, S, F, HCT, TTL) - parte 1', 'TTL', 200, a); lib(f'tab_livre_ttl2_{V}.lib', 'Serie 74, entradas TTL (LS, ALS, S, F, HCT, TTL) - parte 2', 'TTL', 200, z)
a, z = corta(h); lib(f'tab_livre_hc1_{V}.lib', 'Serie 74, entradas CMOS (HC, AC, AHC, C) - parte 1', 'CMOS', 100, a); lib(f'tab_livre_hc2_{V}.lib', 'Serie 74, entradas CMOS (HC, AC, AHC, C) - parte 2', 'CMOS', 100, z)
lib(f'tab_livre_4000_{V}.lib', 'Serie 4000 / 14500 com VDD = 5 V', 'CMOS', 50, g4); lib(f'tab_livre_int_{V}.lib', 'Interface e segundas fontes: 8T, 81LS, 93xx, SN754xx', 'TTL', 200, gi)
lib(f'tab_livre_mpu_{V}.lib', 'Perifericos e memorias de microprocessador, entradas TTL', 'TTL', 200, [c for c in gm if c.ttl]); lib(f'tab_livre_mpuc_{V}.lib', 'Perifericos de microprocessador CMOS, entradas CMOS', 'CMOS', 100, [c for c in gm if c.cmos])
lib(f'tab_livre_intel_{V}.lib', 'Intel 80xx, 81xx e 82xx', 'TTL', 250, gn); lib(f'tab_livre_65xx_{V}.lib', 'Familia 65xx', 'TTL', 200, g6); lib(f'tab_livre_disp_{V}.lib', 'Displays de 7 segmentos (LED)', 'CMOS', 50, gd)
lib(f'tab_livre_z80_{V}.lib', 'Familia Z80 CMOS (Z84C00, Z84C10, Z84C20, Z84C30, Z84C4x)', 'CMOS', 100, gz); lib(f'tab_livre_z80x_{V}.lib', 'EXPERIMENTAL: familia Z80 NMOS (fase do clock de no maximo 2 us). Reprovacao aqui NAO condena o CI', 'CMOS', 250, gzx)
lib(f'tab_livre_exp_{V}.lib', 'EXPERIMENTAL: o datasheet limita o ciclo ou o clock maximo. Reprovacao aqui NAO condena o CI', 'TTL', 200, gx)
# arquivao: um registro por CI, em JSON e em texto
reg = []
def eq(l): return ''.join(l)
for c in g74+g4+gi+gm+gn+g6+gd+gz+gx+gzx:
    reg.append(dict(name=c.nome, pins=c.n, vcc=list(c.v), gnd=list(c.g), levels=[x for x, k in (('TTL', c.ttl), ('CMOS', c.cmos)) if k], description=c.nota, **({'experimental': True} if c.fam.endswith('X') else {}), faults_detected=c.cob[0], faults_modeled=c.cob[1], vectors=[dict(v=x, note=k) if k else dict(v=x) for x, k in zip(c.linhas, c.com)]))
for g in ve.lineares():
    l = [x.split(' ; ', 1) for x in g.l]; reg.append(dict(name=g.nome, pins=g.n, vcc=list(g.v), gnd=list(g.g), levels=['TTL'], description=g.nota, vectors=[dict(v=x[0], note=x[1]) if len(x) > 1 else dict(v=x[0]) for x in l]))
nomes = [x['name'] for x in reg]; assert len(set(nomes)) == len(nomes), [n for n, k in collections.Counter(nomes).items() if k > 1]
base = f'{S}/arquivao/vetores_tabajara_v1.05'
json.dump(dict(format='tabajara-ic-vectors', version='1.05', license='CC BY 4.0', author='Tabajara Labs', date='2026-12-25', supply_volts=5, ics=reg), open(base+'.json','w'), indent=0)
with open(base+'.txt','w') as f:
    f.write('# Tabajara Labs - vetores de teste v1.05 (25/12/2026). (c) 2026 Tabajara Labs, CC BY 4.0. Formato: LEIA-ME / README\n')
    for x in reg: f.write(f"\n.{x['name']} {x['pins']} ; {x['description']}\n" + '\n'.join(y['v'] + (' ; '+y['note'] if 'note' in y else '') for y in x['vectors']) + '\n')
import csv
vis = e | r; mau = {x[0] for x in m1+m2}
with open(base+'_indice.csv','w',newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['CI','pinos','vetores','niveis','descricao'])
    for x in reg: w.writerow([x['name'], x['pins'], len(x['vectors']), '/'.join(x['levels']), x['description']])
print('ARQUIVAO', len(reg), 'CIs', sum(len(x['vectors']) for x in reg), 'vetores'); print('CIs logicos', len(CIS), 'cobertura', sum(c.cob[0] for c in CIS.values()), sum(c.cob[1] for c in CIS.values()))
print('conferidos por fonte externa:', len(vis), 'dos quais com alguma divergencia', len(mau), sorted(mau))
print('so Elnec', len(e), 'so RCT', len(r-e))
