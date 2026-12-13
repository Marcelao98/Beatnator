"""Leitor do PDF do Noteflight (God-Shattering Star, Takeru Kanazaki; transcrição orquestral, 325 c., 90 págs, 4/4).
O Noteflight desenha a notação como caminhos vetoriais (não como fonte musical): cada símbolo é uma forma idêntica,
reconhecida aqui pela assinatura (largura × altura × tipo dos segmentos) e pela posição na pauta.
Saída: dados/partes.json no formato do Beatnator: {pautas: [{nome, notas: [[compasso, tempo, dur, [midi], liga, ex]]}],
marcas: [[compasso, tempo, pauta, texto]]}.  Tempo e duração em semínimas.  Percussão: "midi" = 100 + posição na pauta.
Uso: python ler_pdf.py [--pag N]  (com --pag, imprime a leitura daquela página)"""
import json, pathlib, sys, collections
from fractions import Fraction as F
import pymupdf as fitz

AQUI = pathlib.Path(__file__).parent
PDF = AQUI / 'dados/partitura.pdf'
NOMES = ['Trompa', 'Trompete', 'Trombone', 'Tenor', 'Piano D', 'Piano E', 'Bateria', 'Tons', 'Bumbo', 'Pratos',
         'Tímpano', 'Violino', 'Viola', 'Cello', 'Contrabaixo']
PERC = {'Bateria', 'Tons', 'Bumbo', 'Pratos'}
OITAVA = {'Contrabaixo': -12}                            # contrabaixo soa 8ª abaixo do escrito
SUSTENIDOS = [3, 0, 4, 1, 5, 2, 6]                       # Fá Dó Sol Ré Lá Mi Si (índice de letra, Dó = 0)
BEMOIS = [6, 2, 5, 1, 4, 0, 3]
SEMI = [0, 2, 4, 5, 7, 9, 11]
TOPO = {'sol': 38, 'fa': 26, 'do': 32, 'sol8': 31}       # passo diatônico da linha de cima (oitava*7 + letra)

def ass(x):
    r = x['rect']; it = ''.join(i[0] for i in x['items'])
    return round(r.width, 1), round(r.height, 1), it

def perto(a, b, tol): return abs(a - b) <= tol

def classifica(x):
    w, h, it = ass(x); n = len(it)
    if it == 're' and w <= 0.6 and h > 3: return 'haste'
    if it == 'llll' and w <= 0.6 and h > 6: return 'barra_comp'
    if h < 0.6 and w > 20: return 'linha'
    if it == 're' and h < 0.6 and 4 < w < 12: return 'suplementar'
    if it == 'cccccccc' and perto(w, 3.9, 0.3) and perto(h, 3.1, 0.3): return 'cheia'
    if it == 'cccccccc' and 2.4 <= w < 3.6 and h < 3: return 'cheia_peq'
    if n == 17 and perto(w, 4.0, 0.3) and perto(h, 3.3, 0.3): return 'branca'
    if n == 15 and perto(w, 4.9, 0.3) and perto(h, 3.0, 0.3): return 'semibreve'
    if n == 12 and it.startswith('l') and perto(w, 3.6, 0.3) and perto(h, 3.6, 0.3): return 'xis'
    if it == 'llllcccc' and perto(w, 3.6, 0.3): return 'losango'
    if n == 32 and perto(w, 2.7, 0.3) and perto(h, 9.0, 0.6): return 'sustenido'
    if n == 15 and perto(w, 2.4, 0.3) and perto(h, 8.0, 0.6): return 'bemol'
    if n == 12 and perto(w, 2.1, 0.3) and perto(h, 8.4, 0.6): return 'bequadro'
    if n == 16 and perto(w, 3.3, 0.3) and perto(h, 9.0, 0.6): return 'bandeirola'
    if n == 4 and it == 'cccc' and perto(w, 1.1, 0.2): return 'ponto'
    if n == 20 and perto(w, 3.1, 0.3) and perto(h, 9.1, 0.4): return 'p_seminima'
    if n == 14 and perto(w, 3.1, 0.3) and perto(h, 5.6, 0.4): return 'p_colcheia'
    if n == 25 and perto(w, 4.0, 0.3) and perto(h, 8.5, 0.4): return 'p_semicolcheia'
    if it == 'llll' and perto(w, 3.8, 0.3) and perto(h, 1.5, 0.2): return 'p_retangulo'
    if n == 28 and perto(w, 2.9, 0.3): return 'num3'
    if n == 24 and perto(w, 2.5, 0.3): return 'num6'
    if n == 23 and perto(w, 2.7, 0.3): return 'num5'
    if it == 'llll' and w > 1.5 and h >= 1.3: return 'trave'
    if n == 61: return 'clave_sol'
    if n == 38 and 8 <= h <= 10.5: return 'clave_fa'
    if n == 95: return 'clave_sol8'
    if n == 56: return 'clave_do'
    if 'c' in it and w > 3 and h <= 7 and n <= 8: return 'arco'
    return None

def pautas_da_pagina(linhas):
    ys = sorted({round(r.y0, 1) for r in linhas})
    grupos = [[ys[0]]]
    for y in ys[1:]:
        if y - grupos[-1][-1] <= 6.5: grupos[-1].append(y)
        else: grupos.append([y])
    out = []
    for g in grupos:
        if len(g) == 5: out.append((g[0], 3.0))
        elif len(g) == 3: out.append((g[0], (g[1] - g[0]) / 2))   # tons: linhas 1, 3 e 5 de uma pauta normal
        elif len(g) == 1: out.append((g[0] - 6.0, 3.0))   # 1 linha = a do meio
        else: out.append((g[0], (g[-1] - g[0]) / 4))
    return out

class Pagina:
    def __init__(self, d, pn):
        p = d[pn]; self.pn = pn
        self.sim = collections.defaultdict(list)
        linhas = []
        for x in p.get_drawings():
            if (x.get('fill_opacity') or 0) == 0:
                it = ''.join(i[0] for i in x['items'])
                if (x.get('stroke_opacity') or 0) > 0 and set(it) == {'l'} and x['rect'].height < 12 and x['rect'].width > 3:
                    self.sim['colchete'].append(x)               # colchete de quiáltera (contornado, em 2 metades)
                continue
            c = classifica(x)
            if c == 'linha': linhas.append(x['rect']); continue
            if c: self.sim[c].append(x)
        self.pautas = pautas_da_pagina(linhas)
        assert len(self.pautas) == 15, (pn, len(self.pautas))
        ys = sorted({round(r.y0, 1) for r in linhas})
        self.linhas_y = [[y for y in ys if t - 0.5 <= y <= t + 4 * e + 0.5] for t, e in self.pautas]
        spans = [(s['bbox'], s['text']) for b in p.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']]
        num = [int(t) for bb, t in spans if bb[0] < 70 and bb[1] < 45 and t.strip().isdigit()]
        self.primeiro = num[0] if num else 1
        self.andamentos = [(bb[0], int(t)) for bb, t in spans if t.strip().isdigit() and not (bb[0] < 70 and bb[1] < 45)
                           and not (bb[0] > 560 and bb[1] < 25)]
        topo0, esp0 = self.pautas[0]
        xs = sorted({round(x['rect'].x0, 1) for x in self.sim['barra_comp'] if x['rect'].y0 <= topo0 + 1 and x['rect'].y1 >= topo0 + 11})
        esq = min(r.x0 for r in linhas)
        xs = [x for x in xs if x > esq + 3]
        self.compassos = list(zip([esq] + xs[:-1], xs))

    def pauta_de(self, y):
        best = None
        for i, (t, e) in enumerate(self.pautas):
            dist = 0 if t - 0.5 <= y <= t + 4 * e + 0.5 else min(abs(y - t), abs(y - t - 4 * e))
            if best is None or dist < best[0]: best = (dist, i)
        return best[1]

    def pauta_da_cabeca(self, h):
        """a pauta da cabeça: se ela está fora das pautas, a que tem linhas suplementares chegando até ela"""
        y = cy(h); x = cx(h)
        dist = []
        for i, (t, e) in enumerate(self.pautas):
            b = t + 4 * e
            if t - 1 <= y <= b + 1: return i
            dist.append((min(abs(y - t), abs(y - b)), i))
        dist.sort()
        for dd, i in dist[:2]:
            t, e = self.pautas[i]; b = t + 4 * e
            precisa = int((dd + 0.2) // 3.0)
            if precisa == 0: return i
            lo, hi = (y - 1, t) if y < t else (b, y + 1)
            tem = sum(1 for s_ in self.sim['suplementar'] if abs(cx(s_) - x) < 3.5 and lo <= cy(s_) <= hi)
            if tem >= precisa: return i
        return dist[0][1]

    def compasso_de(self, x):
        for k, (a, b) in enumerate(self.compassos):
            if a - 0.5 <= x < b - 0.2: return k
        return None

def cy(x): r = x['rect']; return (r.y0 + r.y1) / 2
def cx(x): r = x['rect']; return (r.x0 + r.x1) / 2

def ler():
    d = fitz.open(PDF)
    partes = {n: [] for n in NOMES}; marcas = []; diag = []
    clave = {}; arm = {}
    carrega = {}                                             # ligadura vinda do fim da página anterior
    for pn in range(len(d)):
        pg = Pagina(d, pn)
        cab = pg.compassos[0][0] if pg.compassos else 0
        for xx, bpm in pg.andamentos:
            k = pg.compasso_de(xx); marcas.append([pg.primeiro + (k or 0), 0, 'andamento', bpm])
        por = collections.defaultdict(lambda: collections.defaultdict(list))   # pauta -> classe -> símbolos
        todas_cab = [h for c in ('cheia', 'branca', 'semibreve', 'xis', 'losango') for h in pg.sim[c]]
        for c, lst in pg.sim.items():
            for x in lst:
                i_p = pg.pauta_da_cabeca(x) if c in ('cheia', 'branca', 'semibreve', 'xis', 'losango') else pg.pauta_de(cy(x))
                if c in ('num3', 'num6', 'num5', 'colchete'):     # a quiáltera é da pauta da nota mais próxima
                    viz = [h for h in todas_cab if abs(cx(h) - cx(x)) < 30]
                    if viz: i_p = pg.pauta_de(cy(min(viz, key=lambda h: abs(cy(h) - cy(x)) + 0.2 * abs(cx(h) - cx(x)))))
                por[i_p][c].append(x)
        TUP = []
        for c, fat in (('num3', F(2, 3)), ('num6', F(2, 3)), ('num5', F(4, 5))):
            for nm in pg.sim[c]:
                nx, ny = cx(nm), cy(nm)
                cand = [tv['rect'] for tv in pg.sim['trave'] if tv['rect'].x0 - 1 <= nx <= tv['rect'].x1 + 1 and abs((tv['rect'].y0 + tv['rect'].y1) / 2 - ny) < 9]
                col = [q['rect'] for q in pg.sim['colchete'] if q['rect'].y0 - 3 < ny < q['rect'].y1 + 3]
                esq_ = [q for q in col if nx - 25 < q.x1 <= nx + 0.5]; dir_ = [q for q in col if nx - 0.5 <= q.x0 < nx + 25]
                inteiro = [q for q in col if q.x0 < nx < q.x1]
                if inteiro:
                    q = min(inteiro, key=lambda q: abs((q.y0 + q.y1) / 2 - ny)); a, b = q.x0 - 1.5, q.x1 + 0.5
                elif esq_ and dir_:
                    a, b = min(q.x0 for q in esq_) - 1.5, max(q.x1 for q in dir_) + 0.5
                elif cand:
                    t = min(cand, key=lambda t: abs((t.y0 + t.y1) / 2 - ny)); a, b = t.x0 - 4.5, t.x1 + 0.5
                else:
                    a, b = nx - 9, nx + 9
                pref = next(k for k in por if any(x is nm for x in por[k][c]))
                TUP.append(dict(fat=fat, a=a, b=b, y=ny, pauta=pref))
        for i, nome in enumerate(NOMES):
            topo, esp = pg.pautas[i]; S = por[i]
            # claves (a do cabeçalho e mudanças)
            cl = sorted([(x['rect'].x0, {'clave_sol': 'sol', 'clave_fa': 'fa', 'clave_sol8': 'sol8', 'clave_do': 'do'}[c])
                         for c in ('clave_sol', 'clave_fa', 'clave_sol8', 'clave_do') for x in S[c]])
            if cl and cl[0][0] < cab + 30: clave[nome] = cl[0][1]
            mud_clave = [(x0, c) for x0, c in cl if x0 > cab + 30]
            cabecas = [(x, c) for c in ('cheia', 'branca', 'semibreve', 'xis', 'losango') for x in S[c]]
            # armadura: acidentes antes da 1ª cabeça do sistema, sem cabeça logo à direita
            def solto(a):
                return not any(0 < h['rect'].x0 - a['rect'].x1 < 6 and abs(cy(h) - cy(a)) < 4.5 for h, c in cabecas)
            acid = [(x, c) for c in ('sustenido', 'bemol', 'bequadro') for x in S[c]]
            x_1a = min([h['rect'].x0 for h, c in cabecas] + [9999])
            armad = [(x, c) for x, c in acid if x['rect'].x1 < min(x_1a, cab + 60) and solto(x)]
            if nome not in PERC and (armad or pn == 0):
                n_s = sum(c == 'sustenido' for x, c in armad); n_b = sum(c == 'bemol' for x, c in armad)
                arm[nome] = n_s - n_b
            usados = {id(x) for x, c in armad}
            hastes = S['haste']; traves = pg.sim['trave']; bands = pg.sim['bandeirola']; pontos = S['ponto']   # barras podem cruzar pautas
            def clave_em(x0):
                c = clave.get(nome, 'sol')
                for xm, cc in mud_clave:
                    if xm < x0: c = cc
                return c
            # ---- eventos por cabeça
            eventos = []
            for h, tipo in cabecas:
                r = h['rect']; yc = cy(h); k = pg.compasso_de(r.x0)
                if k is None: continue
                s = round((yc - topo) / (esp / 2))
                haste = None
                for st in hastes:
                    q = st['rect']
                    folga = 2.2 if tipo == 'xis' else 1.0          # a haste do × sai da borda, não do centro
                    if q.y0 - folga <= yc <= q.y1 + folga and (perto(q.x0, r.x1 - 0.5, 0.6) or perto(q.x0, r.x0, 0.6)):
                        haste = st; break
                eventos.append(dict(h=h, tipo=tipo, x=r.x0, y=yc, s=s, k=k, haste=haste))
            # durações
            for e in eventos:
                if e['tipo'] == 'semibreve': e['dur'] = F(4); continue
                if e['tipo'] == 'branca': e['dur'] = F(2)
                else: e['dur'] = F(1)
                st = e['haste']
                if st is None: continue
                q = st['rect']; sx = (q.x0 + q.x1) / 2
                ys_h = [o['y'] for o in eventos if o['haste'] is st]
                cima = abs(max(ys_h) - q.y1) < abs(min(ys_h) - q.y0)     # cabeças embaixo = haste pra cima (acorde inteiro)
                nb = 0
                for tv in traves:
                    t = tv['rect']
                    if not (t.x0 - 0.4 <= sx <= t.x1 + 0.4): continue
                    pts = [pp for it in tv['items'] for pp in it[1:] if hasattr(pp, 'x')]
                    if not pts: continue
                    # altura da trave nesse x (interpola as bordas)
                    xs_ = [pp.x for pp in pts]; ys_ = [pp.y for pp in pts]
                    lo, hi = min(ys_), max(ys_)
                    if t.width > 1:
                        esq_ = [pp for pp in pts if pp.x < t.x0 + 0.3]; dir_ = [pp for pp in pts if pp.x > t.x1 - 0.3]
                        if esq_ and dir_:
                            f = (sx - t.x0) / t.width
                            lo = min(pp.y for pp in esq_) * (1 - f) + min(pp.y for pp in dir_) * f
                            hi = max(pp.y for pp in esq_) * (1 - f) + max(pp.y for pp in dir_) * f
                    if hi >= q.y0 - 0.4 and lo <= q.y1 + 0.4 and (lo < q.y0 + 6 if cima else hi > q.y1 - 6):
                        nb += 1
                        if t.width > e.get('_lt', 0): e['_lt'] = t.width; e['grupo'] = id(tv)
                for b in bands:
                    t = b['rect']
                    if (perto(t.x0, q.x1, 0.8) and perto(t.y0, q.y0, 1.5)) if cima else \
                       (perto(t.x0, q.x0, 0.8) and perto(t.y1, q.y1, 1.5)): nb += 1
                e['dur'] = e['dur'] / (2 ** nb); e['traves'] = nb; e['cima'] = cima
            for e in eventos:
                r = e['h']['rect']
                if any(0.3 < p['rect'].x0 - r.x1 < 4.5 and abs(cy(p) - e['y']) < 1.7 for p in pontos): e['dur'] *= F(3, 2)
            # pausas
            pausas = []
            for c, dur0 in (('p_seminima', F(1)), ('p_colcheia', F(1, 2)), ('p_semicolcheia', F(1, 4)), ('p_retangulo', None)):
                for x in S[c]:
                    r = x['rect']; k = pg.compasso_de(r.x0)
                    if k is None: continue
                    dur = dur0
                    if dur is None:                                   # pendurada numa linha = semibreve; sentada = mínima
                        ly = pg.linhas_y[i]
                        dur = F(4) if any(abs(r.y0 - y) < 0.7 for y in ly) else F(2)
                    pausas.append(dict(x=r.x0, k=k, dur=dur, pausa=True, y=cy(x)))
            # pitch
            alter_comp = {}
            for e in sorted(eventos, key=lambda e: e['x']):
                if nome in PERC:
                    e['midi'] = 100 + e['s']; continue
                c = clave_em(e['x']); passo = TOPO[c] - e['s']
                letra = passo % 7; oit = passo // 7
                a = arm.get(nome, 0)
                alt = (1 if a > 0 and letra in SUSTENIDOS[:a] else -1 if a < 0 and letra in BEMOIS[:-a] else 0)
                chave = (e['k'], passo)
                for x, ca in acid:
                    if id(x) in usados: continue
                    r = x['rect']
                    yref = r.y1 - 2.0 if ca == 'bemol' else (r.y0 + r.y1) / 2
                    if 0 < e['h']['rect'].x0 - r.x1 < 6 and abs(yref - e['y']) < 1.3:
                        alter_comp[chave] = {'sustenido': 1, 'bemol': -1, 'bequadro': 0}[ca]
                if chave in alter_comp: alt = alter_comp[chave]
                e['midi'] = 12 * (oit + 1) + SEMI[letra] + alt + OITAVA.get(nome, 0)
            # ligaduras (arco que sai da cabeça pra direita, na mesma altura)
            for e in eventos:
                r = e['h']['rect']
                e['liga'] = any(perto(a['rect'].x0, r.x1, 2.2) and abs(cy(a) - e['y']) < 4.5 and a['rect'].width < 60
                                for a in S['arco'])
            # ---- tempo: por compasso, colunas de x
            for k in range(len(pg.compassos)):
                ev = [e for e in eventos if e['k'] == k] + [p for p in pausas if p['k'] == k]
                if not ev: continue
                def colunas(lst):
                    cols = []                                     # cada coluna: lista de eventos simultâneos
                    for e in sorted(lst, key=lambda e: e['x']):
                        alvo = None
                        for c in cols:
                            if e.get('haste') is not None and any(o.get('haste') is e['haste'] for o in c): alvo = c; break
                            if e.get('tipo') == 'semibreve' and any(o.get('tipo') == 'semibreve' for o in c): alvo = c; break
                            if abs(c[0]['x'] - e['x']) < 1.3: alvo = c; break
                        if alvo is None: cols.append([e])
                        else: alvo.append(e)
                    return cols
                def soma(cols): return sum((min(e['dur'] for e in c) for c in cols), F(0))
                cands = [q for q in TUP if (q['pauta'] == i or (abs(q['pauta'] - i) == 1 and topo - 25 < q['y'] < topo + 4 * esp + 25))
                         and any(q['a'] <= e['x'] <= q['b'] for e in ev)]
                pref = [q for q in cands if q['pauta'] == i]
                misto = any(e.get('cima') is True for e in ev) and any(e.get('cima') is False for e in ev)
                meio = topo + 2 * esp
                def avalia(combo, extra=None):
                    dur = {}
                    for e in ev:
                        dd = e['dur']
                        for q in combo:
                            if q['a'] <= e['x'] <= q['b']: dd *= q['fat']; break
                        dur[id(e)] = dd
                    if extra == 'estende':                        # grupos de trave sem número iguais a um marcado
                        marc = collections.defaultdict(list); livre = collections.defaultdict(list)
                        for e in ev:
                            if 'grupo' not in e: continue
                            (marc if any(q['a'] <= e['x'] <= q['b'] for q in combo) else livre)[e['grupo']].append(e)
                        padroes = {tuple(sorted(o['dur'] for o in g)): next(q['fat'] for q in combo if any(q['a'] <= o['x'] <= q['b'] for o in g)) for g in marc.values()}
                        for g in livre.values():
                            pt = tuple(sorted(o['dur'] for o in g))
                            if pt in padroes:
                                for o in g: dur[id(o)] = o['dur'] * padroes[pt]
                    if extra == 'tudo':                           # quiálteras sem número nenhum (6 colcheias em 2 tempos…)
                        for e in ev: dur[id(e)] = dur[id(e)] * F(2, 3)
                    def cs(lst):
                        cols = colunas(lst); return cols, sum((min(dur[id(e)] for e in c) for c in cols), F(0))
                    cols, tot = cs(ev)
                    if tot == 4: return True, {None: cols}, dur
                    tem_sb = any(e.get('tipo') == 'semibreve' for e in ev) and any(e.get('tipo') not in (None, 'semibreve') for e in ev)
                    if misto or tem_sb:
                        vz = {}
                        for e in ev:
                            v = 'sb' if e.get('tipo') == 'semibreve' and tem_sb else (e['cima'] if 'cima' in e else e['y'] < meio)
                            vz.setdefault(v, []).append(e)
                        if tem_sb and not misto:             # pausas vão com as notas de haste
                            for e in vz.pop(True, []) + vz.pop(False, []): vz.setdefault('h', []).append(e)
                        res = {v: cs(l) for v, l in vz.items()}
                        if all(t == 4 for c, t in res.values()): return True, {v: c for v, (c, t) in res.items()}, dur
                    return False, {None: cols}, dur
                import itertools
                combos = sorted((set(c) for r in range(len(cands) + 1) for c in itertools.combinations(range(len(cands)), r)),
                                key=lambda c: len(c ^ {j for j, q in enumerate(cands) if q in pref}))
                achou = None
                for extra in (None, 'estende', 'tudo'):
                    for cb in combos:
                        combo = [cands[j] for j in cb]
                        if extra == 'estende' and not combo: continue
                        ok, vz, dur = avalia(combo, extra)
                        if ok: achou = (vz, dur); break
                    if achou: break
                if not achou:
                    ok, vz, dur = avalia(pref); achou = (vz, dur)
                vz, dur = achou
                for e in ev: e['dur'] = dur[id(e)]
                for v, cols in vz.items():
                    t = F(0)
                    for c in cols:
                        dd = min(e['dur'] for e in c)
                        for e in c: e['t'] = t
                        t += dd
                    diag.append((pg.primeiro + k, nome, v, t))
            n0 = pg.primeiro
            for e in eventos:
                if 't' not in e: continue
                partes[nome].append([n0 + e['k'], float(e['t']), float(e['dur']), [e['midi']], e['liga'], {}])
        print(f'pág {pn + 1}: c. {pg.primeiro}–{pg.primeiro + len(pg.compassos) - 1}', file=sys.stderr)
    # junta acordes (mesmo compasso, tempo e duração)
    for nome in NOMES:
        g = collections.OrderedDict()
        for n, t, dur, ms, liga, ex in sorted(partes[nome], key=lambda e: (e[0], e[1])):
            key = (n, round(t, 4), round(dur, 4))
            if key in g: g[key][3] = sorted(set(g[key][3] + ms)); g[key][4] = g[key][4] or liga
            else: g[key] = [n, t, dur, ms, liga, ex]
        partes[nome] = list(g.values())
    return partes, marcas, diag, arm

if __name__ == '__main__':
    partes, marcas, diag, arm = ler()
    ruins = [(n, nome, v, float(t)) for n, nome, v, t in diag if t != 4]
    print('armaduras (última):', arm)
    print(f'vozes-compasso: {len(diag)}, somando ≠ 4: {len(ruins)}')
    cont = collections.Counter(nome for n, nome, v, t in ruins)
    print(cont.most_common())
    for r in ruins[:40]: print('  ', r)
    # instrumentos transpositores: a diferença de armadura em quintas vira a transposição (trompa em Fá −7, trompete em Si♭ −2)
    for nome in NOMES:
        if nome in PERC or nome not in arm: continue
        q = (arm[nome] - arm['Piano D']) % 12
        if q:
            tr = -((q * 7) % 12)
            print(f'{nome}: escrita {arm[nome]:+d} quintas, soa {tr} semitons')
            for e in partes[nome]: e[3] = [m + tr for m in e[3]]
    json.dump({'pautas': [{'nome': n, 'notas': partes[n]} for n in NOMES], 'marcas': marcas},
              open(AQUI / 'dados/partes.json', 'w'))
    print('andamentos:', [m for m in marcas if m[2] == 'andamento'])
