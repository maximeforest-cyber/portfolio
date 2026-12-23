"""Les schémas, graphiques et cadres du site d'origine, refaits au stylo.

Trois sources : les <svg class="hl">, les schémas en caractères (<pre class="cmd schema">)
et le diagramme de Gantt. Les traits passent dans le filtre « tremble », les textes non.
"""
import html
import math
import random
import re
from pathlib import Path

from fontTools.ttLib import TTFont

from dessin import B, N, R
from refaits import ETROIT, LARGE

FEUILLE = Path(__file__).resolve().parent.parent / 'feuille'
CLAIR = '#7d92d8'


def _police(nom):
    t = TTFont(FEUILLE / 'polices' / nom)
    return {chr(c): t['hmtx'][g][0] / t['head'].unitsPerEm for c, g in t.getBestCmap().items()}


CHASSE = {400: _police('ecriture.woff2'), 700: _police('ecriture-gras.woff2')}
# Les signes absents de la police se tracent : chasse, puis segments (en fraction du corps, y vers le haut).
SIGNES = {'=': (.52, [(.06, .2, .46, .21), (.06, .36, .46, .37)]), '·': (.3, [(.13, .26, .17, .27)]), '×': (.5, [(.08, .1, .42, .44), (.42, .11, .07, .43)]),
          '–': (.5, [(.05, .27, .45, .28)]), '~': (.5, [(.05, .24, .17, .33), (.17, .33, .31, .23), (.31, .23, .43, .32)]), '*': (.42, [(.2, .3, .21, .66), (.06, .39, .36, .57), (.06, .58, .36, .38)]),
          '<': (.46, [(.4, .5, .06, .28), (.06, .28, .4, .08)]), '>': (.46, [(.06, .5, .4, .28), (.4, .28, .06, .08)]),
          '[': (.34, [(.28, .72, .1, .72), (.1, .72, .1, -.12), (.1, -.12, .28, -.12)]), ']': (.34, [(.06, .72, .24, .72), (.24, .72, .24, -.12), (.24, -.12, .06, -.12)]),
          '#': (.6, [(.22, .7, .14, .02), (.44, .7, .36, .02), (.06, .47, .55, .49), (.04, .23, .52, .25)]),
          '→': (.95, [(.08, .27, .86, .28), (.64, .45, .86, .28), (.86, .28, .65, .1)])}


def largeur(s, corps, gras=400):
    return sum(SIGNES[c][0] if c in SIGNES else CHASSE[gras][c] for c in s) * corps


def ecrire(x, y, s, corps, gras=400, col=N, ancre='start', maxi=None):
    """Une ligne dans son écriture ; réduite si elle dépasse la place donnée."""
    s = s.replace('\u00a0', ' ')
    w = largeur(s, corps, gras)
    if maxi and w > maxi:
        corps, w = corps * maxi / w, maxi
    x -= {'start': 0, 'middle': w / 2, 'end': w}[ancre]
    out, traits = '', ''
    for bout in re.split('([' + re.escape(''.join(SIGNES)) + '])', s):
        if bout in SIGNES:
            traits += ''.join(f'M{x+a*corps:.1f} {y-b*corps:.1f} L{x+c*corps:.1f} {y-d*corps:.1f} ' for a, b, c, d in SIGNES[bout][1])
        elif bout.strip():
            out += f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" font-size="{corps:.1f}" font-weight="{gras}" xml:space="preserve">{html.escape(bout, False)}</text>'
        x += largeur(bout, corps, gras)
    if traits:
        out += f'<path class="stylo" d="{traits.strip()}" stroke="{col}" stroke-width="{corps*(.1 if gras > 400 else .075):.1f}"/>'
    return out


def _ligne(h, x, y, X, Y, dep=0):
    """Un trait tiré à main levée : un peu bombé, il dépasse de `dep` à chaque bout."""
    n = math.hypot(X - x, Y - y) or 1
    u, v = (X - x) / n, (Y - y) / n
    f = h.uniform(-1, 1) * min(2.4, .5 + n * .012)
    a, b = h.uniform(.3, 1) * dep, h.uniform(.3, 1) * dep
    return (f'M{x-u*a:.1f} {y-v*a:.1f} Q{(x+X)/2-v*f:.1f} {(y+Y)/2+u*f:.1f} {X+u*b:.1f} {Y+v*b:.1f} ')


def trace(d, col=B, ep=2, f='none', cls=''):
    return f'<path class="stylo{" " + cls if cls else ""}" d="{d.strip()}" stroke="{col}" stroke-width="{ep}" fill="{f}"/>'


def boite(x, y, w, h, col=B, ep=2, f='#fff', cls='', dep=4):
    g = random.Random(f'{x}{y}{w}{h}')
    d = _ligne(g, x, y, x + w, y, dep) + _ligne(g, x + w, y, x + w, y + h, dep) + _ligne(g, x + w, y + h, x, y + h, dep) + _ligne(g, x, y + h, x, y, dep)
    fond = f'<path d="M{x} {y} h{w} v{h} h{-w} Z" fill="{f}"/>' if f != 'none' else ''
    return fond + trace(d, col, ep, 'none', cls)


def hachures(x, y, w, h, col, pas=6, ep=1.8, sens=1):
    g = random.Random(f'{x}{y}{w}{pas}{sens}')
    d, t = '', -h + pas / 2
    while t < w:
        a, b = max(t, 0), min(t + h, w)            # clippé dans le rectangle
        if b - a > .8:
            ya, yb = h - (a - t), h - (b - t)
            if sens < 0:
                ya, yb = h - ya, h - yb
            d += f'M{x+a:.1f} {y+ya:.1f} L{x+b:.1f} {y+yb:.1f} '
        t += pas * g.uniform(.8, 1.2)
    return trace(d, col, ep) if d else ''


def barre(x, y, w, h, genre):
    """Une barre coloriée au stylo : plus c'est fort, plus c'est serré."""
    col, pas, ep, croise = {'clair': (CLAIR, 7, 1.5, 0), 'moyen': (B, 6, 1.5, 0), 'croise': (B, 7, 1.5, 1), 'plein': (B, 3.4, 2.2, 0),
                            'noir': (B, 3.4, 2.2, 1), 'rouge': (R, 3.4, 2.2, 0)}[genre]
    return (boite(x, y, w, h, col, 1.6, '#fff', dep=1.5) + hachures(x, y, w, h, col, pas, ep) + (hachures(x, y, w, h, col, pas, ep, -1) if croise else ''))


def pointe(x, y, a, t=9, col=R, ep=2.2):
    u, v = (x - t * math.cos(a + .55), y - t * math.sin(a + .55)), (x - t * math.cos(a - .5), y - t * math.sin(a - .5))
    return trace(f'M{u[0]:.1f} {u[1]:.1f} L{x} {y} L{v[0]:.1f} {v[1]:.1f}', col, ep)


F = '<g filter="url(#tremble)">'
GENRE = {'b23': 'clair', 'b25': 'plein', 'p1': 'clair', 'p2': 'moyen', 'p3': 'croise', 'p4': 'noir'}
CORPS = {'hl-t': (20, 700, B), 'hl-s': (17.5, 400, N), 'hl-l': (17.5, 400, R), 'hl-z': (19, 700, B)}


def _attrs(s):
    return {k: float(v) if re.fullmatch(r'-?[\d.]+', v) else v for k, v in re.findall(r'([\w:-]+)="([^"]*)"', s)}


def refaire(m):
    """Un <svg class="hl"> tracé à la règle devient un croquis ; titres, descriptions et liens restent."""
    s = m[0]
    tete, corps = re.match(r'(<svg[^>]*>)(.*)</svg>', s, re.S).groups()
    dire = ''.join(re.findall(r'^(?:<title.*?</title>|<desc.*?</desc>)+', corps, re.S))
    corps = re.sub(r'<defs>.*?</defs>', '', corps[len(dire):], flags=re.S)
    # chaque rangée de cases gagne quelques pixels en bas : l'écriture a des jambages que la police d'origine n'avait pas
    bas = sorted({a['y'] + a['height'] for a in map(_attrs, re.findall(r'<rect ([^>]*)', corps)) if 'hl-tuile' in a['class']})
    dy = lambda y: y + 7 * sum(b <= y for b in bas)
    if bas:
        haut_ = float(re.search(r'viewBox="0 0 \d+ (\d+)', tete)[1])
        tete = tete.replace(f' {haut_:.0f}"', f' {dy(haut_):.0f}"').replace(f'height="{haut_:.0f}"', f'height="{dy(haut_):.0f}"')

        def rect(m):
            a = _attrs(m[0])
            y, x, w = a['y'], a['x'], a['width']
            if 'hl-tuile' in a['class'] and w < 200:       # et les cases voisines ne se touchent plus
                x, w = x + 3, w - 6
            return f'<rect class="{a["class"]}" x="{x}" y="{dy(y)}" width="{w}" height="{dy(y + a["height"]) - dy(y)}"'
        corps = re.sub(r'<rect [^>/]*', rect, corps)
        corps = re.sub(r'<text [^>]*', lambda m: re.sub(r' y="([^"]*)"', lambda q: f' y="{dy(float(q[1])) + 3 * ("hl-s" in m[0]) - 3 * ("hl-l" in m[0]) - 1 * ("hl-t" in m[0]) - 3 * ("hl-z" in m[0])}"', m[0]), corps)
        corps = re.sub(r' (y[12])="([^"]*)"', lambda m: f' {m[1]}="{dy(float(m[2]))}"', corps)
        corps = re.sub(r'points="([^"]*)"', lambda m: 'points="' + ' '.join(f'{x},{dy(float(y))}' for x, y in (p.split(',') for p in m[1].split())) + '"', corps)
    cadres = [_attrs(r) for r in re.findall(r'<rect ([^>]*)', corps)]
    larg = float(re.search(r'viewBox="0 0 (\d+)', tete)[1])

    def place(a):
        dans = [c for c in cadres if c['class'] not in GENRE and c['class'] != 'hl-num' and c['x'] <= a['x'] <= c['x'] + c['width'] and c['y'] <= a['y'] <= c['y'] + c['height']]
        if not dans or a.get('text-anchor') == 'end':
            return None if a['x'] > 60 else larg - a['x'] - 4
        c = min(dans, key=lambda c: c['width'] * c['height'])
        num = any(n['class'] == 'hl-num' and abs(n['y'] + 14 - a['y']) < 9 and c['x'] < n['x'] < c['x'] + c['width'] for n in cadres)
        return c['x'] + c['width'] - a['x'] - (38 if num else 5)

    def morceau(h):
        fond, dessus, mots = '', '', ''
        for t in re.finditer(r'<rect ([^>]*?)(?:/>|>(<title>.*?</title>)</rect>)|<text ([^>]*)>(.*?)</text>|<line ([^>]*)/>|<polyline ([^>]*)/>|<path class="lk fin" d="M(\S+) (\S+)V(\S+)"/>', h, re.S):
            if t[1]:
                a = _attrs(t[1])
                b, k = (a['x'], a['y'], a['width'], a['height']), a['class']
                if k == 'hl-num':
                    cx, cy = b[0] + b[2] / 2 - 1, b[1] + 9
                    fond += trace(f'M{cx+4} {cy-13} C{cx-12} {cy-15} {cx-17} {cy-3} {cx-13} {cy+7} C{cx-8} {cy+16} {cx+11} {cy+14} {cx+14} {cy+2} C{cx+16} {cy-9} {cx+3} {cy-15} {cx-6} {cy-11}', R, 1.8)
                elif k in GENRE:
                    fond += '<g>' + (t[2] or '') + barre(*b, GENRE[k]) + '</g>'
                elif k == 'hl-zone':
                    fond += boite(*b, B, 1.8, 'none', 'tirets')
                else:
                    fond += boite(*b, R if 'dmarc' in k else B, 2.6 if 'dmarc' in k else 2, '#fff', 'hl-tuile')
            elif t[3]:
                a = _attrs(t[3])
                if a['class'] == 'hl-n':
                    mots += ecrire(a['x'] - 1, a['y'] + 2, t[4], 18, 700, R, 'middle')
                else:
                    z, g, c = CORPS[a['class']]
                    mots += ecrire(a['x'], a['y'], html.unescape(t[4]), z, g, c, a.get('text-anchor', 'start'), place(a)).replace('<text ', '<text class="halo" ' if a['class'] == 'hl-l' and not t[4].startswith('ou ') else '<text ')
            elif t[7]:
                dessus += trace(_ligne(random.Random(1), float(t[7]), float(t[8]), float(t[7]), float(t[9])), N, 1.8)
            else:
                a = _attrs(t[5] or t[6])
                p = [(a['x1'], a['y1']), (a['x2'], a['y2'])] if t[5] else [tuple(map(float, q.split(','))) for q in a['points'].split()]
                g = random.Random(str(p))
                d = _ligne(g, *p[0], *p[1]) if len(p) == 2 else 'M' + ' L'.join(f'{x} {y}' for x, y in p)
                (x, y), (X, Y) = p[-2:]
                dessus += trace(d, R, 2, cls='hl-flux') + pointe(X, Y, math.atan2(Y - y, X - x))
        return fond, dessus, mots

    liens = ''
    for ouvre, dedans in re.findall(r'(<a [^>]*>)(.*?)</a>', corps, re.S):
        f, _, t = morceau(dedans)
        liens += f'{ouvre}{F}{f}</g>{t}</a>'
    f, d, t = morceau(re.sub(r'<a .*?</a>', '', corps, flags=re.S))
    return tete + dire + (F + f + '</g>' if f else '') + liens + (F + d + '</g>' if d else '') + t + '</svg>'


# ------------------------------------------------------------ schémas en caractères
CW, LH = 10, 32
TRAITS = {'─': 'gd', '═': 'gd', '│': 'hb', '┌': 'db', '┐': 'gb', '└': 'dh', '┘': 'gh', '├': 'hbd', '┤': 'hbg', '┬': 'gdb', '┴': 'gdh', '┼': 'gdhb', '►': 'g', '◄': 'd', '▼': 'h', '▲': 'b'}
VERS_ = {'g': (-1, 0), 'd': (1, 0), 'h': (0, -1), 'b': (0, 1)}
INV = {'g': 'd', 'd': 'g', 'h': 'b', 'b': 'h'}


def lire_caracteres(nom):
    """Le schéma large, et sa version en hauteur que feuille.css montre sur téléphone."""
    def un(m):
        texte = LARGE.get(nom) or html.unescape(re.sub(r'<[^>]+>', '', m[2]))
        # ses mots sont plus courts que ceux d'une police de code : on resserre ces deux trous
        texte = re.sub(r'(-client/|surveillance »)( {2,})(\([^()\n]*\))', lambda t: t[1] + ' ' + t[3] + t[2][1:], texte)
        texte = re.sub(r'\)( +)ou( +)une ligne', ') ou une ligne', texte)
        legende_ = re.search(r'aria-label="[^"]*"', m[1])[0]
        return ('<div class="croquis" tabindex="0" role="region" aria-label="Schéma, à faire défiler s\'il dépasse">'
                + _croquis(texte, legende_, 'large') + _croquis(ETROIT[nom], legende_, 'etroit') + '</div>')
    return un


def _croquis(texte, legende_, cls):
    lignes = texte.strip('\n').rstrip().split('\n')
    plat = [re.sub('[{}]', ' ', q) for q in lignes]
    marge = min(len(q) - len(q.lstrip()) for q in plat if q.strip())
    centres = [[(c.start() - marge, c.end() - marge) for c in re.finditer(r'\{[^}]*\}', q)] for q in lignes]
    lignes = [q.rstrip()[marge:] for q in plat]
    nc = max(map(len, lignes))
    g = [q.ljust(nc) for q in lignes]
    # un bord droit décalé d'une case dans le texte d'origine : on le remet sur le cadre
    if sum(q[-1] in '┐│┘' for q in g) > len(g) * .6:
        g = [q[:-2] + ' │' if q[0] + q[-2:] == '││ ' else q for q in g]
    X, Y = lambda c: c * CW + CW / 2, lambda r: r * LH + LH / 2

    # les cadres : un ┌ et le ┐ de sa ligne, fermés plus bas aux mêmes colonnes
    cadres = []
    for r, q in enumerate(g):
        for c, z in enumerate(q):
            if z == '┌' and '┐' in q[c:]:
                e = q.index('┐', c)
                for b in range(r + 1, len(g)):
                    if g[b][c] == '└' and g[b][e] == '┘':
                        cadres.append((r, c, b, e))
                        break
                    if g[b][c] not in '│├┤┼' or (g[b][e] not in '│├┤┼►◄' and b - r > len(g)):
                        break
    bord = set()
    for r, c, b, e in cadres:
        bord |= {(r, k, s) for k in range(c, e + 1) for s in 'gd'} | {(b, k, s) for k in range(c, e + 1) for s in 'gd'}
        bord |= {(k, c, s) for k in range(r, b + 1) for s in 'hb'} | {(k, e, s) for k in range(r, b + 1) for s in 'hb'}
        bord -= {(r, c, 'g'), (b, c, 'g'), (r, e, 'd'), (b, e, 'd'), (r, c, 'h'), (r, e, 'h'), (b, c, 'b'), (b, e, 'b')}

    fond = ''.join(f'<path d="M{X(c)} {Y(r)} H{X(e)} V{Y(b)} H{X(c)} Z" fill="#fff"/>' for r, c, b, e in cadres)
    # les demi-traits de chaque case, puis les longues lignes qu'ils forment
    demi = {}
    for r, q in enumerate(g):
        for c, z in enumerate(q):
            for s in TRAITS.get(z, ''):
                demi[(r, c, s)] = 'double' if z == '═' else 'cadre' if (r, c, s) in bord else 'lien'
    h, bleu, rouge = random.Random(nc * len(g)), '', ''
    for sens, (a, b) in (('x', 'gd'), ('y', 'hb')):
        for i in range(len(g) if sens == 'x' else nc):
            suite = []                              # (début, fin, genre) en demi-cases
            for j in range(nc if sens == 'x' else len(g)):
                r, c = (i, j) if sens == 'x' else (j, i)
                for s, p in ((a, 2 * j), (b, 2 * j + 1)):
                    k = demi.get((r, c, s))
                    if not k:
                        continue
                    if suite and suite[-1][1] == p and suite[-1][2] == k:
                        suite[-1][1] = p + 1
                    else:
                        suite.append([p, p + 1, k])
            for d, f, k in suite:
                u = CW if sens == 'x' else LH
                lettre = lambda r, c: 0 <= r < len(g) and g[r][c] not in ' ' + ''.join(TRAITS)
                haut, bas = (sens == 'y' and d % 2 == 0 and lettre(d // 2 - 1, i), sens == 'y' and f % 2 == 0 and lettre(f // 2, i))
                d, f = d * u / 2 + (9 if f - d > 1 else 3) * haut, f * u / 2 - 3 * bas     # les jambages du mot du dessus gardent leur place
                for dec in ((-3, 3) if k == 'double' else (0,)):
                    q = (d, Y(i) + dec, f, Y(i) + dec) if sens == 'x' else (X(i), d, X(i), f)
                    t = _ligne(h, *q, 3 if k == 'cadre' else 0)
                    if k == 'cadre':
                        bleu += t
                    else:
                        rouge += t
    tetes = ''
    for r, q in enumerate(g):
        for c, z in enumerate(q):
            if z in '►◄▼▲':
                dx, dy, an = {'►': (4, 0, 0), '◄': (-4, 0, math.pi), '▼': (0, 9, math.pi / 2), '▲': (0, -9, -math.pi / 2)}[z]
                tetes += trace(f'M{X(c)} {Y(r)} L{X(c)+dx} {Y(r)+dy}', R, 2.2) + pointe(X(c) + dx, Y(r) + dy, an, 11, R, 2.4)

    mots = ''
    titres = {(r + 1, c, e) for r, c, b, e in cadres}
    for r, q in enumerate(g):
        for t in re.finditer(r'[^\s' + ''.join(TRAITS) + r']+(?: [^\s' + ''.join(TRAITS) + r']+)*', q):
            a, b = t.span()
            sur_bord = any(r in (y, Y2) and c < a < e for y, c, Y2, e in cadres)
            tit = sur_bord or any(r == y and c < a < e for y, c, e in titres)
            z, gras, col = 24 if nc > 100 else 21, 700 if tit else 400, B if tit else N
            sous = r + 1 < len(g) and any(g[r + 1][k] in '│▼┬' for k in range(a + 1, b - 1)) and not any(y < r <= Y2 and c < a < e for y, c, Y2, e in cadres)
            dispo = (b - a + .6) * CW
            w = min(largeur(t[0], z, 700 if sous or sur_bord else gras), dispo)
            y = Y(r) + (1 if tit and not sur_bord else 7)
            accol = next(((d, f) for d, f in centres[r] if d <= a and b <= f), None)
            if accol or sous or sur_bord:           # centré sur son trait, ou dans l'ouverture du cadre
                x = sum(accol or (a, b)) / 2 * CW
                dedans = accol and any(y_ < r < Y2 and c < a < e for y_, c, Y2, e in cadres)
                suite_ = accol and r and any(d < accol[1] and f > accol[0] for d, f in centres[r - 1])
                suivie = accol and r + 1 < len(g) and any(d < accol[1] and f > accol[0] for d, f in centres[r + 1])
                fort = bool(sous or sur_bord or suivie) and not dedans and not suite_
                mots += ecrire(x, y, t[0], z, 700 if fort else 400, B if fort else N, 'middle', max(dispo, w) if not accol else (accol[1] - accol[0] + 1) * CW)
                x -= w / 2
            else:
                x = a * CW
                mots += ecrire(x, y, t[0], z, gras, col, 'start', dispo)
            # l'écriture est plus étroite que ses colonnes : le trait voisin vient jusqu'au mot
            vers = lambda k, s_: 0 <= k < nc and s_ in TRAITS.get(q[k], '') and q[k] not in '►◄'
            pas = [(x - 7, (a - 1) * CW)] if vers(a - 2, 'd') else []
            if vers(b + 1, 'g'):
                pas.append((x + w + 7, (b + 1) * CW))
            for u, v in pas:
                if abs(u - v) > 3:
                    d = _ligne(h, u, Y(r), v, Y(r))
                    if sur_bord:
                        bleu += d
                    else:
                        rouge += d
    W, H = nc * CW + 8, len(g) * LH + 6
    return (f'<svg class="dessin {cls}" viewBox="-4 -3 {W} {H}" width="{W}" height="{H}" role="img" {legende_}>'
            f'{F}{fond}{trace(bleu, B, 2.1)}{trace(rouge, R, 2) if rouge else ""}{tetes}</g>{mots}</svg>')


# ------------------------------------------------------------ Gantt et légendes
def gantt(m):
    s = m[0]
    r = {k: [_attrs(x) for x in re.findall(rf'<rect class="{k}" ([^>]*)', s)] for k in ('gp', 'gr', 'gr plus')}
    h = random.Random(s)
    d = ''.join(_ligne(h, x, -3, x, 29) for x in range(60, 301, 60))
    out = trace(d, '#b9c5ec', 1.2)
    for k, y, genre in (('gp', 2, 'clair'), ('gr', 14, 'plein'), ('gr plus', 14, 'rouge')):
        out += ''.join(barre(a['x'], y, a['width'], 9, genre) for a in r[k])
    return f'<svg viewBox="0 0 336 26" width="336" height="26" aria-hidden="true" focusable="false">{F}{out}</g></svg>'


def case(genre):
    return f'<svg class="case" viewBox="0 0 30 18" width="30" height="18" aria-hidden="true" focusable="false">{F}{barre(3, 3, 24, 12, genre)}</g></svg>'


def legende(cls, genres):
    def un(m):
        it = iter(genres)
        return m[1] + re.sub(r'<li>', lambda _: '<li>' + case(next(it)), m[2])
    return lambda h: re.sub(rf'(<ul class="{cls}">)(.*?</ul>)', un, h, flags=re.S)


def au_stylo(page, nom=''):
    page = re.sub(r'<svg class="hl".*?</svg>', refaire, page, flags=re.S)
    page = re.sub(r'<pre class="cmd schema"([^>]*)>(.*?)</pre>', lire_caracteres(nom), page, flags=re.S)
    page = re.sub(r'<svg viewBox="0 0 336 10".*?</svg>', gantt, page, flags=re.S)
    page = legende('legende', ['clair', 'moyen', 'croise', 'noir'])(page)
    return legende('legende-g', ['clair', 'plein', 'rouge'])(page)


# ------------------------------------------------------------ cadres et filets, servis en SVG
def fichiers():
    h = random.Random(5)

    def onde(n, y, amp, vert=False):
        pts = [(i * n / 6, y + h.uniform(-amp, amp)) for i in range(7)]
        q = lambda p: f'{p[1]:.1f} {p[0]:.1f}' if vert else f'{p[0]:.1f} {p[1]:.1f}'
        d = 'M' + q(pts[0])
        for a, b in zip(pts[1:], pts[2:]):
            d += f' Q{q(a)} {q(((a[0]+b[0])/2, (a[1]+b[1])/2))}'
        return d + ' L' + q(pts[-1])

    ent = lambda w, h_, plus='': f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h_}" viewBox="0 0 {w} {h_}"{plus}>'
    # 12 px de coin, le trait passe à 6 px du bord ; les coins dépassent un peu
    def cadre(col):
        c = f'fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round"'
        d = ('M2 6.5 L12 6 C70 4.8 150 7.2 228 6 L237 5.4 M234.4 2 L234 12 C235.2 80 232.9 150 234 228 L234.6 238 '
             'M238 233.6 L228 234 C160 235.1 80 232.8 12 234 L3 234.7 M5.6 237 L6 228 C4.9 150 7.1 80 6 12 L6.6 3')
        return ent(240, 240) + f'<path d="{d}" {c}/></svg>\n'
    (FEUILLE / 'cadre.svg').write_text(cadre(B))
    for nom, col, ep in (('trait', B, 1.6), ('trait-rouge', '#e2566b', 2.4)):
        s = f'fill="none" stroke="{col}" stroke-width="{ep}" stroke-linecap="round" vector-effect="non-scaling-stroke"'
        (FEUILLE / f'{nom}-v.svg').write_text(ent(6, 300, ' preserveAspectRatio="none"') + f'<path d="{onde(300, 3, 1, True)}" {s}/></svg>\n')
        if nom == 'trait':
            (FEUILLE / f'{nom}-h.svg').write_text(ent(300, 6, ' preserveAspectRatio="none"') + f'<path d="{onde(300, 3, 1)}" {s}/></svg>\n')
