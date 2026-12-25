#!/usr/bin/env python3
"""Construit les pages du site : index.html, 404.html et projets/*.html.

Les textes sont dans _construire/textes/ : c'est là qu'on écrit, jamais dans les
pages construites. Puis, depuis la racine du dépôt : python3 _construire/construire.py
"""
import html
import re
from html.parser import HTMLParser
from pathlib import Path
import competences
from croquis import au_stylo, fichiers
from dessin import *
from figures import FIGURES
from petits import FILTRE, I, petit
from schemas import SCHEMAS

ICI = Path(__file__).resolve().parent
TEXTES, SITE = ICI / 'textes', ICI.parent
ACCUEIL = (TEXTES / 'index.html').read_text()
V = 23  # à augmenter à chaque changement de feuille.css, feuille.js, entree.js, entree/ ou favicon.png (cache de Cloudflare)
VERT = '#106a3e'
MAIL = 'maxime.foresttt@gmail.com'
LI = 'https://www.linkedin.com/in/maxime-forest-cyber'
GH = 'https://github.com/maximeforest-cyber'
CHERCHE = "Je cherche une alternance d'administrateur systèmes, réseaux et sécurité, à partir de septembre 2027."


def insec(h):
    """Dans les titres : « pare-feu » jamais coupé, le « ? » jamais seul à la ligne."""
    def un(m):
        t = re.sub(r'(?<![\w-])[Pp]are-feu', r'<span class="ins">\g<0></span>', m[0])
        return re.sub(r' ([?:;!])', '\u00a0\\1', t)
    h = re.sub(r'<(h[1-4]|th)\b[^>]*>.*?</\1>', un, h, flags=re.S)
    # « », : ; ? ! ne commencent jamais une ligne (hors commandes et balises)
    bouts = re.split(r'(<(?:pre|code|title)\b.*?</(?:pre|code|title)>|<[^>]*>)', h, flags=re.S)
    for i in range(0, len(bouts), 2):
        bouts[i] = re.sub(r' ([:;?!»])', '\u00a0\\1', bouts[i]).replace('« ', '«\u00a0')
    return ''.join(bouts)


def main_(t):
    """Texte pour l'écriture à la main : elle n'a ni « · » ni « – »."""
    return re.sub(r'\s*·\s*', ', ', t).replace(' – ', ' à ').replace('–', '-').replace('—', ',')


def tete(src, base, source):
    """L'en-tête : titre, description, adresse et aperçu de partage viennent du texte d'origine."""
    un = lambda r: re.search(r, src, re.S)[0]
    if source == '404.html':
        partage = '<meta name="robots" content="noindex">'
    else:
        og = re.findall(r'<meta property="og:[^>]*>', src)
        assert len(og) >= 6, source
        partage = '\n'.join([un(r'<link rel="canonical"[^>]*>')] + og + re.findall(r'<script type="application/ld\+json">.*?</script>', src, re.S))
    return f'''<!DOCTYPE html>
<!-- Page construite : le texte se modifie dans _construire/textes/{source}, puis python3 _construire/construire.py -->
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
{un(r'<title>.*?</title>')}
{un(r'<meta name="description"[^>]*>')}
<meta name="author" content="Maxime Forest">
<meta name="theme-color" content="#ffffff">
{partage}
<link rel="icon" type="image/png" href="{base}favicon.png?v={V}">
<link rel="preload" href="{base}feuille/polices/ecriture-gras.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}feuille/polices/ecriture.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}feuille/feuille.css?v={V}">
</head>
'''


pied = lambda base: f'''<footer>
<p><svg class="copie" viewBox="0 0 24 24" role="img" aria-label="Copyright"><path d="M15 2.6C8 .8 2 6 2.2 12.4c.2 6 5 9.6 10.4 9.2 5.600-.4 9.600-4.800 9.200-10.400C21.400 6 17.400 2.400 11.600 2.300M15.800 8.600c-2-2.400-7.200-1.600-7.400 3.200-.2 5 5.200 6 7.800 3.200"/></svg> 2026 Maxime Forest</p>
<p>Mes idées, mes choix, mes projets. Claude Code a tenu le stylo.</p>
</footer>
<script src="{base}feuille/feuille.js?v={V}"></script>
</body>
</html>
'''


def svg(ident, boite, traits, reste, attrs):
    """Un dessin : les traits passent dans le filtre qui les fait trembler, les textes non."""
    x, y, w, h = boite
    return f'''<svg {attrs} viewBox="{x} {y} {w} {h}" xmlns="http://www.w3.org/2000/svg">
<defs><filter id="{ident}" filterUnits="userSpaceOnUse" x="{x}" y="{y}" width="{w}" height="{h}"><feTurbulence baseFrequency=".02" numOctaves="2" seed="9"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter></defs>
<g filter="url(#{ident})" aria-hidden="true">{traits}</g>
{reste}
</svg>'''


# ---------------------------------------------------------------- accueil

def note(x, y, s, lien, sub=(), a='start', titre=None):
    """Un nom de projet au stylo rouge : (soulignement, lien)."""
    sub = [sub] if isinstance(sub, str) else sub
    w = len(s) * 10.2
    X = x - w / 2 if a == 'middle' else x
    W2 = max([w] + [len(q) * 7.9 for q in sub])
    X2 = x - W2 / 2 if a == 'middle' else x
    haut = 42 + 25 * len(sub)
    # le rond au stylo qui se trace au survol
    c, d, l, r = y - 27, y + 13, X - 11, X + w + 13
    rond = (f'<path class="rond" pathLength="1" d="M{l+16:.0f} {c+4} C{l-8:.0f} {c+6} {l-8:.0f} {d-2} {l+18:.0f} {d} '
            f'C{l+w*.5:.0f} {d+4} {r-8:.0f} {d+3} {r:.0f} {d-12} C{r+7:.0f} {c+8} {r-14:.0f} {c-3} {l+8:.0f} {c+7}"/>')
    textes = T(x, y, s, R, 23, 700, a) + ''.join(T(x, y + 32 + i * 25, q, R, 19, 400, a) for i, q in enumerate(sub))
    nom = f' aria-label="{titre}"' if titre else ''
    return SOU(X, y + 9, w), f'<a href="{lien}"{nom}><rect class="zone" x="{X2-8:.0f}" y="{y-28}" width="{W2+16:.0f}" height="{haut}"/>{rond}{textes}</a>'


LIENS = dict(superviz='superviz.html', proxy='proxy.html', hsrp='hsrp.html', glbp='glbp.html', infra='infra-site.html', archi='archisite.html', rioca='maquette-rioca.html',
             nas='nas-gpo.html', gpo='nas-gpo.html#partie-5', audit='audit-ad.html', x='radius-8021x.html', stp='spanning-tree.html',
             lab='homelab.html', stage='#stage-pyroalliance', mac='mac-flooding.html', glpi='glpi.html', lab2='homelab-si.html', poche='sitedepoche.html', un='#premiere-annee')
K = {k: v if v[0] == '#' else 'projets/' + v for k, v in LIENS.items()}

g = ''.join([L(660,122,600,180),L(700,122,765,180),L(600,238,665,280),L(765,238,700,280),L(680,302,680,362),L(630,398,592,398),L(528,398,502,398),L(680,432,680,540),
 L(752,550,945,335),D(757,565,945,350),L(757,575,945,512),D(757,588,945,525),L(752,597,945,680),D(735,603,945,695),D(1000,352,1000,488),D(1000,532,1000,668),
 L(1060,328,1122,328),P('M1062 346 C1100 392 1205 392 1252 345',B,2.6),L(1060,508,1145,508),L(1060,688,1145,688),
 nuage(680,92),routeur(595,210,.9),routeur(770,210,.9),switch(680,292,.62),mur(680,397),switch(560,400,.52),tour(475,398,.85),switch(680,572,1.15),
 switch(1000,332,.88),switch(1000,512,.88),switch(1000,692,.88),tour(1150,330,.9),nas(1300,328,.9),pc(1185,512,.85),pc(1185,692,.85),tour(1085,125,.85),portable(1325,120,.75),P('M440 772 C640 760 1000 778 1395 765',B,2)])
nn = [note(845,168,'HSRP',K['hsrp'],'un 2e accès à Internet'),note(845,236,'GLBP',K['glbp'],'deux PC, deux routeurs'),note(745,385,'Infra-Site',K['infra'],'DMZ, pare-feu'),
 note(440,478,'ArchiSite',K['archi'],'le site en HTTPS'),note(590,645,'Maquette RIOCA',K['rioca'],'VLAN, DHCP, domaine'),note(440,592,'SUPERVIZ',K['superviz'],'19 équipements'),note(702,492,'Proxy',K['proxy']),
 note(1100,418,'GPO',K['gpo']),note(1163,418,'Audit AD',K['audit']),note(1318,418,'NAS',K['nas'],'en RAID 1','middle'),
 note(1240,500,'802.1X',K['x'],['le VLAN de','son service']),note(1018,585,'Spanning Tree',K['stp'],'des liens de secours'),
 note(1130,112,'Homelab',K['lab'],['un ancien PC','devenu serveur']),note(1290,185,'Stage',K['stage'],'Pyroalliance'),
 note(440,822,'MAC flooding',K['mac'],'sur un réseau de test'),note(650,822,'GLPI',K['glpi'],'un serveur dans Azure'),
 note(845,822,'Homelab n°2',K['lab2'],'un petit SI défendu'),note(1045,822,'Site de Poche',K['poche'],'un site client'),note(1245,822,'1re année',K['un'],'8 projets')]
t = (T(680,100,'Internet',B,24,600,'middle')+T(1050,62,'Chez moi',B,21)+T(1275,62,'En entreprise',B,21)+T(1010,293,'2e étage',B,19)
 +T(1010,474,'1er étage',B,19)+T(1010,654,'Rez-de-chaussée',B,19)+T(440,742,'Schéma simplifié',B,18,400)+''.join(b for a,b in nn))
PC = svg('stylo', (426,26,984,844), g+''.join(a for a,b in nn), t, 'class="dessin grand"')

g = ''.join([L(175,345,105,390),L(215,345,285,390),L(95,445,165,500),L(295,445,225,500),L(195,518,195,560),L(195,625,195,745),L(245,592,318,592),
 L(140,790,85,880),D(155,792,102,880),L(188,792,188,880),D(203,792,203,880),L(245,790,305,880),D(262,788,322,880),D(112,900,150,900),D(236,900,272,900),L(310,920,225,985),L(322,920,335,1001),
 nuage(195,320,.8),routeur(85,420,.85),routeur(305,420,.85),switch(195,510,.55),mur(195,592,.95),switch(283,592,.36),tour(340,592,.7),switch(195,770,1.05),switch(70,900,.62),switch(193,900,.62),switch(314,900,.62),tour(215,1025,.8),nas(335,1022,.75),
 P('M20 1166 C120 1160 260 1172 370 1164',B,2),tour(46,1262,.75),portable(238,1264,.5),P('M20 1330 C120 1324 260 1336 370 1328',B,2)])
nn = [note(195,413,'HSRP',K['hsrp'],(),'middle'),note(195,457,'GLBP',K['glbp'],(),'middle'),note(22,590,'Infra-Site',K['infra']),note(278,665,'ArchiSite',K['archi']),note(20,715,'Maquette RIOCA',K['rioca']),note(284,776,'SUPERVIZ',K['superviz']),note(215,716,'Proxy',K['proxy']),
 note(20,965,'Spanning Tree',K['stp']),note(20,1015,'802.1X',K['x']),note(215,1090,'GPO',K['gpo'],(),'middle'),note(215,1138,'Audit AD',K['audit'],(),'middle'),note(335,1090,'NAS',K['nas'],(),'middle'),
 note(88,1254,'Homelab',K['lab'],['un ancien PC']),note(282,1254,'Stage',K['stage'],'Pyroalliance'),note(20,1370,'MAC flooding',K['mac']),note(215,1370,'GLPI',K['glpi']),note(20,1422,'Homelab n°2',K['lab2']),note(215,1422,'Site de Poche',K['poche']),note(20,1474,'1re année',K['un'])]
t = T(195,328,'Internet',B,20,600,'middle')+T(20,1198,'Chez moi',B,18)+T(212,1198,'En entreprise',B,18)+''.join(b for a,b in nn)
TEL = svg('stylo-tel', (0,256,390,1238), g+''.join(a for a,b in nn), t, 'class="dessin petit"')


def section(ident):
    """Le contenu d'une rubrique de l'accueil actuel, sans son titre."""
    m = re.search(rf'<section id="{ident}">\s*<div class="wrap">(.*?)</div>\s*</section>', ACCUEIL, re.S)
    s = re.sub(r'<div class="folio">.*?</h2></div></div>', '', m[1], flags=re.S)
    return s


def annees(s):
    """<div class="year"><h3>…</h3><span>…</span></div> → une ligne manuscrite."""
    def un(m):
        i = ' id="premiere-annee"' if m[1].startswith('Première') else ''
        return f'<h3 class="annee"{i}>{main_(m[1])} <span>{main_(m[2])}</span></h3>'
    return re.sub(r'<div class="year"><h3>(.*?)</h3><span>(.*?)</span></div>', un, s)


def vh(t):
    """Complément lu à voix haute : sans lui, toutes les fiches ont le même nom."""
    return f'<span class="vh"> : {re.sub("<.*?>", "", t)}</span>'


def projet(m):
    a = m[0]
    p = lambda r: (re.search(r, a, re.S) or [None, ''])[1]
    ident, meta, titre = p(r'id="(.*?)"'), p(r'<p class="meta">(.*?)</p>'), p(r'<h3>(.*?)</h3>')
    desc = p(r'</h3>\s*(<p>.*?</p>)')
    res = re.search(r'<p class="resultat">.*?</p>', a, re.S)
    fiche = p(r'<div class="fiche">(.*?)</div>\s*</details>')
    doc = re.search(r'<a class="doc" href="(.*?)">(.*?)</a>', a)
    tags = p(r'<ul class="tags">(.*?)</ul>')
    tags = ', '.join(re.findall(r'<li>(.*?)</li>', tags))
    h = f'<a href="{doc[1]}">{titre}</a>' if doc and doc[1].endswith('.html') else titre
    corps = desc + (res[0] if res else '') + fiche.replace('<h4>', '<h5>').replace('</h4>', '</h5>') + f'<p class="outils"><b>Outils et notions :</b> {tags}</p>'
    if ident == 'stage-pyroalliance':
        corps += f'<p class="outils"><b>Compétences du BTS :</b> {competences.ligne("Stage au service informatique de Pyroalliance")}</p>'
    s = (f'<article class="projet" id="{ident}">\n{petit(VIGNETTES[ident])}\n<h4>{h}</h4>\n<p class="quand">{re.sub("(,| ·) 2026(?=,| ·|$)", "", meta)}</p>\n'
         f'<details><summary>En bref{vh(titre)}</summary><div class="fiche">{corps}</div></details>\n')
    if doc and not doc[1].endswith('.html'):
        s += f'<p class="fichier"><a href="{doc[1]}">{doc[2]}</a></p>\n'
    return s + '</article>'


VIGNETTES = {'stage-pyroalliance': 'stage', 'projet-maquette': 'baie', 'projet-glpi': 'inventaire', 'projet-infra-site': 'mur', 'projet-hsrp': 'deux-routeurs',
             'projet-glbp': 'partage', 'projet-archisite': 'site', 'projet-radius-8021x': 'badge', 'projet-spanning-tree': 'boucle', 'projet-mac-flooding': 'inonde',
             'projet-nas-gpo': 'nas', 'projet-audit-ad': 'score', 'projet-proxy': 'proxy', 'projet-superviz': 'surveille', 'projet-nextcloud': 'cloud',
             'projet-web-ftp': 'transfert', 'projet-utilisateurs-ad': 'compte', 'projet-scripts-gpo': 'script', 'projet-calcul-ip': 'calcul',
             'projet-medicaments': 'medicament', 'projet-centrecall': 'casque', 'projet-serveur': 'composants', 'projet-homelab': 'serveur',
             'projet-homelab-si': 'dmz', 'projet-sitedepoche': 'boutique', 'veille-exigences-messagerie': 'courrier-sur', 'veille-dmarc-france': 'france',
             'veille-rfc-9989': 'norme', 'veille-iot': 'camera', 'veille-black-basta': 'rancon', 'veille-edr-killer': 'aveugle'}

# Projets : la liste complète, sous la maquette
pj = section('projets')
pj = re.sub(r'<p class="sub">.*?</p>\s*<p class="cote">.*?</p>', '', pj, flags=re.S)
pj = re.sub(r'<article.*?</article>', projet, pj, flags=re.S)
# Les quatre à lire en premier : sortis de leur année, leur résultat visible sans rien ouvrir
AVANT = ''
for i in ('audit-ad', 'superviz', 'proxy', 'homelab-si'):
    un = re.search(rf'<article class="projet" id="projet-{i}">.*?</article>', pj, re.S)[0]
    res = re.search(r'<p class="resultat"><b>Résultat :</b> (.*?)</p>', un, re.S)
    pj = pj.replace(un, '')
    AVANT += un.replace(res[0], '').replace('<details>', f'<p class="obtenu">{res[1][0].upper() + res[1][1:]}</p>\n<details>', 1) + '\n'
pj = f'<div class="year"><h3>À lire en premier</h3><span>quatre projets</span></div>\n<div class="grid devant">{AVANT}</div>\n' + pj
pj = re.sub(r'<div class="grid( devant)?[^"]*">', r'<div class="projets\1">', annees(pj))

# À propos : le texte, les repères, puis le CV à déplier
ap = section('a-propos')
cv = re.search(r'<div class="cv">.*?(?=\s*</details>)', ap, re.S)[0]
cv = cv.replace('<h4>', '<h3>').replace('</h4>', '</h3>')
ap = re.search(r'<div class="about">(.*?</dl>)\s*</div>', ap, re.S)[1]
ap += f'<details class="mon-cv" id="cv"><summary>Consulter le CV</summary>{cv}</details><p><a href="cv-maxime-forest.pdf" download>Télécharger le CV (PDF)</a></p>'

# Compétences : une ligne par domaine
cp = section('competences')
lignes = ''
COMP = {'Systèmes': 'baie', 'Réseaux et sécurité': 'mur', 'Virtualisation et cloud': 'vm', 'Gestion de parc et support': 'casque', 'Développement': 'code'}
for c in re.findall(r'<div class="card skill">(.*?)</div>', cp, re.S):
    h = re.sub(r'<span.*?</span>', '', re.search(r'<h3>(.*?)</h3>', c)[1]).strip()
    n = re.search(r'<p>(.*?)</p>', c)
    li = [x.replace(' · ', ', ') for x in re.findall(r'<li>(.*?)</li>', c)]
    lignes += f'<div><dt>{petit(COMP[h])}{h}{" (bases)" if n else ""}</dt><dd><ul class="suite">' + ''.join(f'<li>{x}</li>' for x in li) + '</ul>' + (f'<p class="quand">{n[1]}</p>' if n else '') + '</dd></div>\n'
cp = f'<p>Les compétences soulignées mènent à la partie du compte rendu ou du stage qui les montre en pratique.</p><dl class="comp">{lignes}</dl>'

pa = section('parcours')
PARC = iter(['depart', 'boutique', 'postes', 'courrier', 'ecole', 'equerre', 'diplome'])


def etape(m):
    """Une ligne du parcours : un dessin, les dates, et la liste à déplier."""
    a = re.sub(r'<ul>.*?</ul>', lambda u: f'<details><summary>Le détail{vh(re.search("<h4>(.*?)</h4>", m[0])[1])}</summary>{u[0]}</details>', m[0], flags=re.S)
    return re.sub(r'(<li[^>]*>)', r'\1' + petit(next(PARC)), a, count=1)


pa = re.sub(r'          <li(?: class="\w+")?>\s*<p class="when">.*?\n          </li>', etape, pa, flags=re.S)
ce = section('certifications')


def certif(m):
    d = dict(re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', m[0]))
    v = f'<p>{d["Vérifier"][0].upper() + d["Vérifier"][1:]}</p>' if 'Vérifier' in d else ''
    v = v.replace('<a', 'Vérifier : <a', 1).replace('<p>Le', '<p>le')
    return f'<p class="quand">Délivré par {d["Délivré par"]}, le {d["Délivré le"]}</p>{v}'


ce = re.sub(r'<dl class="x509">.*?</dl>', certif, ce, flags=re.S)
ce = re.sub(r'(<p class="cert-desc">En pratique.*?</p>)', r'<details><summary>En pratique</summary>\1</details>', ce, flags=re.S)
ve = annees(re.sub(r' class="sub"', '', section('veille')))
ve = ve.replace('class="grid g3"', 'class="veilles"').replace('<div class="grid g2">', '<div class="veilles">')
ve = re.sub(r'(<h[34]>)((?:(?!</h[34]>).)*)(</h[34]>)((?:(?!<h[34]>).)*?<summary>Lire la veille)(</summary>)', lambda m: m[1] + m[2] + m[3] + m[4] + vh(m[2]) + m[5], ve, flags=re.S)
ve = re.sub(r'(<article class="card" id="(.*?)">)', lambda m: m[1] + petit(VIGNETTES[m[2]]), ve)
ve, n = re.subn(r'( J.ai choisi ce thème.*?)</p>\s*(<p>Ma méthode.*?</p>)', r'</p><details class="methode"><summary>Pourquoi ce thème, et ma méthode</summary><p>\1</p>\2</details>', ve, flags=re.S)
assert n == 1
ce = ce.replace('class="grid g2"', 'class="certifs"')

ct = f'''<p>Vous avez une alternance à proposer, ou une question sur mon parcours ? Écrivez-moi, je réponds rapidement.</p>
<ul class="joindre">
<li><span>E-mail</span> <a href="mailto:{MAIL}">{MAIL}</a></li>
<li><span>LinkedIn</span> <a href="{LI}" rel="noopener">linkedin.com/in/maxime-forest-cyber</a></li>
<li><span>GitHub</span> <a href="{GH}" rel="noopener">github.com/maximeforest-cyber</a></li>
</ul>'''


RUB = {'a-propos': 'etiquette', 'projets': 'crayon', 'competences': 'outils', 'parcours': 'plan', 'certifications': 'certificat', 'veille': 'loupe', 'contact': 'mot'}


def plie(s, debut, noms):
    """Une période plus ancienne : son titre et ses petits dessins, le reste se déplie."""
    def un(m):
        assert m[2].count('<div') == m[2].count('</div') and m[2].count('<article') == m[2].count('</article'), debut
        vues = ''.join(petit(n) for n in noms)
        return f'<details class="pli"><summary>{m[1]}<span class="apercu">{vues}</span></summary>{m[2]}</details>\n'
    s, n = re.subn(rf'(<h3 class="annee"[^>]*>{debut}.*?</h3>)(.*?)(?=<h3 class="annee"|$)', un, s, flags=re.S)
    assert n == 1, debut
    return s


pj = plie(pj, 'Première', [VIGNETTES['projet-' + n] for n in ('nextcloud', 'web-ftp', 'utilisateurs-ad', 'scripts-gpo', 'calcul-ip', 'medicaments', 'centrecall', 'serveur')])
ve = plie(ve, 'Ancienne', ['camera', 'rancon', 'aveugle'])


def rub(ident, titre, corps, cls=''):
    corps = re.sub(r'\n\s+', '\n', corps)
    return f'<section class="rub{cls}" id="{ident}">\n<h2>{titre}{petit(RUB[ident])}</h2>\n<div class="corps">\n{corps}\n</div>\n</section>\n'


# L'entrée : du papier en 3D, avant l'accueil
ENTREE = f'<script src="feuille/entree.js?v={V}"></script>\n'
page = tete(ACCUEIL, '', 'index.html').replace('<link rel="stylesheet"', ENTREE + '<link rel="stylesheet"') + f'''<body class="accueil">
{FILTRE}
<a class="saut" href="#contenu">Aller au contenu</a>
<main id="contenu">
<div class="une">
<header class="moi">
<h1>Maxime Forest</h1>
<p>Étudiant en BTS SIO option SISR à Vernon.</p>
<p class="cherche">{CHERCHE}</p>
<ul class="joindre-vite">
<li><a href="cv-maxime-forest.pdf">CV</a></li><li><a href="mailto:{MAIL}">E-mail</a></li><li><a href="{LI}" rel="noopener">LinkedIn</a></li><li><a href="{GH}" rel="noopener">GitHub</a></li>
</ul>
<p class="mode"><span class="sur-pc">À droite, mes</span><span class="sur-tel">Mes</span> projets sur la maquette de RIOCA, une entreprise fictive. Cliquez sur un nom en rouge pour lire le compte rendu.</p>
<nav class="rubriques" aria-label="Rubriques">
<ul><li><a href="#a-propos">À propos</a></li><li><a href="#projets">Liste des projets</a></li><li><a href="#competences">Compétences</a></li><li><a href="#parcours">Parcours</a></li><li><a href="#certifications">Certifications</a></li><li><a href="#veille">Veille</a></li></ul>
</nav>
</header>
<nav class="maquette" id="maquette" aria-label="Mes projets, sur le dessin de la maquette">
{PC}
{TEL}
</nav>
</div>
{rub('a-propos', 'À propos', ap)}{rub('projets', 'Projets et stages', pj)}{rub('competences', 'Compétences', cp)}{rub('parcours', 'Parcours', pa)}{rub('certifications', 'Certifications', ce)}{rub('veille', 'Veille', ve)}{rub('contact', 'Contact', ct)}</main>
''' + pied('')
page = page.replace('(sujet 2)', '(sujet\u00a02)')
page = re.sub(r'(<p class="(?:quand|meta|when)">)(.*?)(</p>)', lambda m: m[1] + main_(m[2]) + m[3], page)
(SITE / 'index.html').write_text(insec(au_stylo(page)))

# ---------------------------------------------------------------- comptes rendus

# Le schéma de HSRP change avec la partie lue

C = 'currentColor'
e = lambda etats, s: f'<g class="e {" ".join("e"+c for c in etats)}">{s}</g>'
croix = lambda x, y, k=1: P(f'M{x-20*k} {y-20*k} L{x+20*k} {y+20*k} M{x+21*k} {y-21*k} L{x-22*k} {y+21*k}', R, 5)
rond_ = lambda x, y: f'<ellipse cx="{x}" cy="{y}" rx="17" ry="16" stroke="{R}" stroke-width="2.8" fill="{W}"/>'
traits = ''.join([
    f'<g class="r1">{L(235,170,155,245,C)}{L(150,310,240,385,C)}{routeur(150,275,1.2,C)}</g>',
    f'<g class="r2">{L(305,170,390,245,C)}{L(395,310,305,385,C)}{routeur(395,275,1.2,C)}</g>',
    f'<g class="com">{L(272,425,272,490,C)}{L(272,578,272,660,C)}{switch(272,408,.85,C)}</g>',
    nuage(270,122,1.2), e('01245678', mur(272,535,1.2) + switch(272,695,1.25)), e('3', routeur(272,535,1.2,VERT) + pc(272,695,1.2)),
    e('05', croix(194, 208)), e('7', croix(196, 349)),
    e('4', fl(176, 246, 226, 199, R, 2.8, 12)),
    e('7', P('M205 560 C40 560 -4 420 78 318', R, 3) + fl(60, 344, 80, 314, R, 3, 14)),
    e('6', rond_(196, 349) + rond_(194, 208) + rond_(186, 140)),
    e('8', P('M196 390 C172 440 176 590 206 594 C300 604 420 606 440 566 C452 500 452 410 424 382 C370 358 226 360 186 406', R, 3)),
])
S = lambda x, y, s, c=B, z=22, w=600, a='start': T(x, y, s, c, z, w, a)
textes = ''.join([
    e('01245678', S(270,132,'Internet',B,27,600,'middle')), e('3', S(270,120,'Internet',B,25,600,'middle') + S(270,143,'simulé',B,20,400,'middle')),
    f'<g class="r1">{S(110,352,"RNET1",C,22,600,"middle")}</g><g class="r2">{S(445,352,"RNET2",C,22,600,"middle")}</g>',
    f'<g class="com">{S(350,414,"SWNET",C)}</g>', e('01245678', S(355,542,'Pare-feu') + S(378,702,'Switch cœur') + S(272,775,'puis les trois étages',B,20,400,'middle')),
    e('3', S(350,530,'Un routeur à la',VERT,20) + S(350,555,'place du pare-feu',VERT,20) + S(340,702,'Un PC du LAN')),
    e('05', S(45,190,'accès',R)+S(45,216,'coupé',R)), e('05', S(420,190,'il prend',VERT)+S(420,216,'le relais',VERT)),
    e('234', S(110,378,'105, actif',VERT,19,400,'middle')+S(445,378,'100, en secours',B,19,400,'middle')),
    e('5', S(110,378,'95, en secours',B,19,400,'middle')+S(445,378,'100, actif',VERT,19,400,'middle')),
    e('23', S(105,432,'IP virtuelle',R,20,600,'middle')+S(105,456,'192.168.3.249',R,19,400,'middle')),
    e('4', S(40,182,'IP SLA : un ping',R,19)+S(40,206,'toutes les 5 s',R,19)),
    e('6', S(196,357,'1',R,21,700,'middle')+S(194,216,'2',R,21,700,'middle')+S(186,148,'3',R,21,700,'middle')),
    e('7', S(28,590,'la route visait',R,20)+S(28,614,'encore RNET1',R,20)),
    e('8', S(100,480,'pas doublés',R,21,600,'middle')),
])
SCHEMA = svg('stylo', (20,46,490,740), traits, f'<g aria-hidden="true">{textes}</g>',
             'class="dessin schema" preserveAspectRatio="xMidYMin slice" role="img" aria-label="Schéma de l’accès à Internet de RIOCA. La légende dit ce qui se passe dans la partie lue."')

LEGENDES = [
    "En vert, le trafic passe par RNET2.",
    "Avant : un seul routeur, un seul accès.",
    "Le pare-feu envoie tout à l'IP virtuelle. RNET1 y répond, RNET2 attend.",
    "Dans Packet Tracer : un routeur à la place du pare-feu, un PC à la place des étages.",
    "Si le ping échoue, la priorité de RNET1 passe de 105 à 95.",
    "Tests 7 et 9 : RNET1 tombe à 95 et RNET2, à 100, devient actif.",
    "1 : RNET1 ou son câble vers SWNET. 2 : son lien vers l'opérateur. 3 : l'opérateur.",
    "La panne : le trafic allait toujours vers RNET1, même coupé.",
    "SWNET et le pare-feu ne sont pas doublés. Les deux accès finissent chez le même opérateur.",
]


# ------------------------------------------------ découper une partie, et n'en montrer que le début

class Blocs(HTMLParser):
    """Coupe un morceau de page en blocs de premier niveau."""
    VIDES = {'img', 'br', 'col', 'hr', 'wbr', 'source', 'input'}

    def __init__(self, s):
        super().__init__(convert_charrefs=False)
        self.s, self.n, self.debut, self.blocs = s, 0, 0, []
        self.lignes = [0]
        for x in s.splitlines(True):
            self.lignes.append(self.lignes[-1] + len(x))
        self.feed(s)
        self.close()
        assert self.n == 0, 'balises mal fermées'

    def ici(self):
        l, c = self.getpos()
        return self.lignes[l - 1] + c

    def handle_starttag(self, tag, attrs):
        if self.n == 0:
            self.debut = self.ici()
        if tag not in self.VIDES:
            self.n += 1
        elif self.n == 0:
            self.blocs.append((tag, self.get_starttag_text()))

    def handle_startendtag(self, tag, attrs):
        if self.n == 0:
            self.blocs.append((tag, self.get_starttag_text()))

    def handle_endtag(self, tag):
        self.n -= 1
        if self.n == 0:
            self.blocs.append((tag, self.s[self.debut:self.s.index('>', self.ici()) + 1]))


nu = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def contenu(h):
    """« 3 captures, 1 tableau » : ce qu'on trouve en dépliant."""
    n = {'capture': len(re.findall(r'<figure class="shot', h)), 'schéma': len(re.findall(r'<figure class="(?:hl-fig|graph)|<pre class="cmd schema', h)),
         'tableau': len(re.findall(r'<table', h)), 'extrait de commandes': len(re.findall(r'<pre class="cmd"', h))}
    pl = {'tableau': 'tableaux', 'extrait de commandes': 'extraits de commandes'}
    return ', '.join(f'{v} {k if v == 1 else pl.get(k, k + "s")}' for k, v in n.items() if v)


LOURD = re.compile(r'<(figure|pre|table|details|aside)')


def plier(corps, titre):
    """Le début reste visible, la suite se déplie. Une suite courte n'est pas pliée."""
    b = [x for _, x in Blocs(corps).blocs]
    if not LOURD.search(corps) and len(nu(corps)) < 700:
        return corps
    vu = 0
    if b[0].startswith('<p') or (len(nu(b[0])) < 420 and not LOURD.search(b[0]) and not b[0].startswith('<h')):
        vu = 1
        if nu(b[0]).endswith(':') and len(b) > 1 and not LOURD.search(b[1]) and len(nu(b[1])) < 420:
            vu = 2
    reste = ''.join(b[vu:])
    if not reste or (not LOURD.search(reste) and len(nu(reste)) < 450):
        return corps
    quoi = contenu(reste)
    vues = re.findall(r'<img src="([^"]+)"[^>]*?width="(\d+)" height="(\d+)"', reste)[:3]
    vues = ''.join(f'<img src="{a}" width="{w}" height="{h}" alt="" loading="lazy">' for a, w, h in vues)
    return (''.join(b[:vu]) + f'<details class="suite-partie"><summary>{"Lire la suite" if vu else "Lire cette partie"}{vh(titre)}'
            + (f' <small>({quoi})</small>' if quoi else '') + (f'<span class="vues">{vues}</span>' if vues else '') + f'</summary><div class="depli">{reste}</div></details>')


# Le dessin d'une partie se choisit d'après son titre ; jamais deux fois le même sur une page.
MOTS = [(r'^Mettre un site', 'site'), (r'^Laisser entrer', 'badge cle'), (r'^Modifier sans', 'enonce crayon'), (r'^Dévier', 'routeur switch'), (r'^Alerter', 'alerte'), (r'^Surveiller', 'surveille'), (r'^Bloquer', 'interdit'), (r'^Choisir', 'choix'),
        (r'^Contexte|^Cadrer|^Besoins|^Le projet$|^Objectif', 'enonce personne crayon'), (r'principes|^Choix|Les choix|pourquoi ces choix', 'choix noeud'), (r'RAID', 'raid'), (r'Baie', 'baie cable'),
        (r'NAT', 'nat'), (r'VTP|VLAN', 'vlan'), (r'Routage|HSRP à GLBP', 'routeur'), (r'réseau local|ACL', 'filtre'), (r'[Pp]are-feu|segmentation', 'mur filtre'), (r'Switch', 'switch'),
        (r'mise en ligne', 'cloud'), (r'TLS|HTTPS|[Cc]ertificat', 'https certificat cle'), (r'Autorité', 'certificat'), (r'Docker|Kuma', 'conteneurs'), (r'carte graphique', 'carte'), (r'pilote', 'engrenage'),
        (r'Panne d.un lien', 'cable'), (r'panne|Panne|Anomalies', 'panne interdit'), (r'AVG|Un routeur par client', 'partage deux-routeurs'), (r'Algorithmes', 'calcul'), (r'Base de données|historique', 'base'),
        (r'[Ss]auvegarde', 'sauvegarde restaure'), (r'FTPS?$|fichiers en|FTP$', 'transfert dossier'), (r'Sécurisation|durci|Protection|port-security', 'cadenas bouclier'), (r'Accès des dév', 'code'),
        (r'distance|SSH', 'cle portable terminal'), (r'mobile', 'telephone'), (r'noms?$', 'inventaire azure donnees'), (r'inventaire|Inventaire', 'inventaire composants'), (r'Azure|Machine virtuelle', 'azure vm'),
        (r'Données personnelles|RGPD', 'donnees'), (r'couleur', 'choix'), (r'rapports|règles$|Fiche', 'enonce score plan'), (r'Worker', 'surveille'), (r'Relecture', 'loupe'), (r'modèle', 'choix score'),
        (r'garde-fous', 'arret interdit'), (r'comparaison|performances', 'graphe'), (r'^Utilisation|Script de', 'terminal script'), (r'Zero Trust', 'badge'), (r'^Le contre-audit', 'bilan graphe'), (r'[Aa]udit', 'loupe score'), (r'plan de rem', 'plan'),
        (r'Risques', 'alerte interdit'), (r'attaque|Attaque', 'attaque switch'), (r'saturée', 'inonde'), (r'Wireshark', 'loupe'), (r'Windows|Active Directory|domaine|Contrôleur', 'domaine compte'),
        (r'GPO|[Ss]tratégies', 'gpo'), (r'droits|permissions|Partages', 'droits dossier'), (r'lecteurs', 'lecteurs'), (r'NPS', 'serveur'), (r'Groupes|Organisation|invités', 'compte personne badge'), (r'Extinction', 'arret'),
        (r'[Pp]ostes?', 'casque panneau'), (r'script', 'script'), (r'Évolutions|suite|améliorations', 'suite idee plan'), (r'Arbre', 'boucle'), (r'[Tt]ests?|Validation|Vérif|réussis', 'tests chrono loupe'),
        (r'Difficultés|Problèmes', 'noeud panne'), (r'Bilan|retiens', 'bilan idee'), (r'[Ll]imites|essayé', 'limite'), (r'[Ss]chéma|Architecture|architecture|Maquette|Environnement|Réseau', 'schema plan'),
        (r'étapes', 'plan suite'), (r'web', 'site'), (r'Installation', 'serveur vm'), (r'Configuration|Mise en|centralisée|Adresse', 'engrenage terminal'), (r'.', 'crayon idee terminal chrono')]


def dessin_de(titre, pris):
    for motif, noms in MOTS:
        if re.search(motif, titre):
            for n in noms.split():
                if n in I and n not in pris:
                    pris.add(n)
                    return n
    raise SystemExit(f'pas de dessin pour « {titre} »')


VERS = {'maquette-rioca': 'maquette', 'radius-8021x': 'radius-8021x', 'intranet-web-ftp': 'web-ftp', 'utilisateurs-active-directory': 'utilisateurs-ad'}


def vignette(page):
    if page.startswith('homelab-si'):
        return 'dmz'
    return VIGNETTES['projet-' + VERS.get(page, page)] if not page.startswith('homelab') else 'serveur'


def figures_(s):
    """Une image faite dans un logiciel de dessin devient un croquis ; l'original reste à un clic."""
    def un(m):
        voir = ' <a href="' + m[1] + '">Voir le schéma d\'origine</a>'
        return '<figure class="shot trace"><div class="croquis">' + FIGURES[m[2]](m[3]) + '</div><figcaption>' + m[4] + voir + '</figcaption></figure>'
    return re.sub(r'<figure class="shot"><a href="([^"]*/(' + '|'.join(FIGURES) + r')\.webp)"><img [^>]*?alt="([^"]*)"[^>]*></a><figcaption>(.*?)</figcaption></figure>', un, s, flags=re.S)


# Les émojis en couleur deviennent des pastilles et des signes au stylo, avec leur nom pour les lecteurs d'écran.
_signe = lambda d, col, dit: f'<svg class="icone" viewBox="0 0 24 24" width="20" height="20" role="img" aria-label="{dit}"><path d="{d}" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SIGNES_ = {'🔴': '<span class="pastille rouge"><span class="vh">rouge</span></span>', '🟢': '<span class="pastille vert"><span class="vh">vert</span></span>',
           '✅': _signe('M4 13 L10 20 L21 3', '#106a3e', 'réussi'), '⚠️': _signe('M12 3 L22 21 L2 20.4 Z M12 9.5 L12.2 14.6 M12.2 17.6 L12.3 17.8', '#b32121', 'attention')}


def signes(s):
    for a, b in SIGNES_.items():
        s = s.replace(a, b)
    assert not re.search('[\U0001F300-\U0001FAFF\u2705\u274c\u26a0]', s)
    # les longs noms techniques des tableaux peuvent passer à la ligne après _ / .
    cellule = lambda m: m[1] + re.sub(r'(?<![<\w/])[\w./-]{13,}(?![^<]*>)', lambda q: re.sub(r'([_/]|\.(?=\w{4}))(?=\w)', r'\1<wbr>', q[0]), m[2]) + m[3]
    s = re.sub(r'(<td[^>]*>)(.*?)(</td>)', cellule, s, flags=re.S)
    # une cellule faite seulement de liens : au téléphone, on les agrandit pour le doigt
    return re.sub(r'<td>((?:<a [^>]*>[^<]*</a>[,\s]*)+)</td>', r'<td class="liens">\1</td>', s)


CERCLE = P('M10 164 C-4 158 -3 92 11 86 C180 82 370 84 540 85 C556 95 556 156 541 165 C370 168 190 166 6 162', R, 4)
point = lambda t: t if t.rstrip()[-1] in '.!?' else t.rstrip() + '.'


def compte_rendu(nom):
    src = (TEXTES / f'projets/{nom}.html').read_text()
    un = lambda r: re.search(r, src, re.S)[1]
    h1, lead, kicker = un(r'<h1>(.*?)</h1>'), un(r'<p class="lead">(.*?)</p>'), main_(re.sub(r'</?b>', '', un(r'class="kicker">(.*?)</p>')))
    ess = dict(re.findall(r'<div><dt>(.*?)</dt><dd>(.*?)</dd></div>', un(r'<dl class="facts[^>]*>(.*?)</dl>'), re.S))
    mots = ', '.join(re.findall(r'<li>(.*?)</li>', un(r'<ul class="tags">(.*?)</ul>')))
    bloc = lambda k: f'<div><h2>{k}</h2><p>{point(ess[k])}</p></div>'

    if nom == 'hsrp':
        img = re.search(r'<img [^>]*>', ess['La preuve'])[0]
        preuve = ess['La preuve'].replace(img, '')
        faits = f"""<div class="deux">{bloc('Le problème')}{bloc('La difficulté')}</div>
<h2>La preuve</h2>
<figure class="preuve"><div>{img}<svg viewBox="0 0 770 252" aria-hidden="true">{CERCLE}{T(588,133,'3 pings perdus','#ff8a8a',26,700)}</svg></div><figcaption aria-hidden="true">3 pings perdus</figcaption></figure>
<p>{point(preuve)}</p>
<div class="deux">{bloc('La limite')}{bloc('Le cadre')}</div>"""
        schema, legende, cls = SCHEMA, ''.join(f'<span class="e e{i}">{x}</span>' for i, x in enumerate(LEGENDES)), ' suivi'
    else:
        # le résultat d'abord : c'est ce qu'on cherche en premier, surtout sur téléphone
        faits = f'<div class="deux">{"".join(bloc(k) for k in sorted(ess, key=lambda k: k != "Résultat"))}</div>'
        haut, traits_, textes_, legende = SCHEMAS[nom]
        liens_ = '<a ' in textes_
        schema = svg('stylo', (0, 0, 490, haut), traits_, textes_ if liens_ else f'<g aria-hidden="true">{textes_}</g>',
                     'class="dessin schema"' + (' role="group" aria-label="Les étapes du homelab"' if liens_ else f' role="img" aria-label="{legende}"'))
        cls = ''
        if isinstance(legende, list):
            schema = schema.replace(f'aria-label="{legende}"', f'aria-label="{legende[0]}"')
            legende = ''.join(f'<span class="e e{i}">{x}</span>' for i, x in enumerate(legende))

    # « Points clés » cite déjà les outils : pas deux listes
    outils = '' if 'Points clés' in ess else f'<p class="outils"><b>Outils et notions :</b> {mots}</p>\n'
    comp_bts = competences.ligne(nom)
    comp_bts = comp_bts and f'<p class="outils"><b>Compétences du BTS :</b> {comp_bts}</p>\n'
    article = un(r'<article>(.*?)<nav class="pager"')
    parties, pris = '', {vignette(nom)} if nom != 'hsrp' else set()
    for n, tit, corps in re.findall(r'<div class="part" id="partie-(\d+)">\s*<h2><span class="n">\d+</span>(.*?)</h2>(.*?)</div>\s*(?=<div class="part"|$)', article, re.S):
        d = dessin_de(nu(tit), pris)
        parties += f'<section class="part" id="partie-{n}">\n{petit(d)}\n<h2><span>{n}.</span> {main_(tit)}</h2>\n<div class="texte">{plier(corps, tit)}</div>\n</section>\n'
    assert parties.count('<section') == article.count('<div class="part"'), nom

    pager = ''
    for a, sens, t_ in re.findall(r'<a (?:class="next" )?href="(.*?)"><span>(.*?)</span>(.*?)</a>', un(r'<nav class="pager"[^>]*>(.*?)</nav>')):
        pager += f'<a href="{a}">{petit(vignette(a[:-5]))}<span>{sens}</span> {main_(t_)}</a>'
    page = tete(src, '../', f'projets/{nom}.html') + f"""<body class="compte-rendu">
<a class="saut" href="#contenu">Aller au contenu</a>
{FILTRE}
<p class="retour"><a href="../#maquette">Revenir à la maquette</a><span class="qui"><a href="../">Maxime Forest</a>, en recherche d'alternance pour septembre 2027. <a href="../cv-maxime-forest.pdf">Mon CV</a></span></p>
<main class="page" id="contenu">
<header class="titre">
<p class="kicker">{kicker}</p>
<h1>{main_(h1)}</h1>
<p>{lead}</p>
</header>
<div class="cote">
<figure class="colle{cls}" data-etat="0">
{schema}
<figcaption>{legende}</figcaption>
</figure>
</div>
<div class="faits">
{faits}
{outils}{comp_bts}</div>
<article class="suite-cr">
{parties}</article>
<nav class="pager" aria-label="Autres comptes rendus">{pager}</nav>
<p class="signe">Maxime Forest. {CHERCHE} <a href="../cv-maxime-forest.pdf">Mon CV</a> <a href="mailto:{MAIL}">M'écrire</a></p>
</main>
""" + pied('../')
    page = page.replace('href="../index.html', 'href="../')
    (SITE / f'projets/{nom}.html').write_text(insec(signes(figures_(au_stylo(page, nom)))))


fichiers()
for f in sorted((TEXTES / 'projets').glob('*.html')):
    compte_rendu(f.stem)

# ---------------------------------------------------------------- page introuvable
# Servie à n'importe quelle adresse, même /projets/xyz/ : tous ses liens partent de la racine.

lire = lambda r: re.search(r, PERDU, re.S)[1]
PERDU = (TEXTES / '404.html').read_text()
dit = lambda y, a, b, col=B: T(215, y - 4, a, B, 23, 600) + T(215, y + 24, b, col, 20, 400)
traits = ''.join([
    fl(110, 118, 110, 176, B, 2.6, 12), fl(110, 268, 110, 326, B, 2.6, 12), fl(110, 418, 110, 476, B, 2.6, 12),
    nuage(110, 82, .85), tour(106, 222, .85), P('M88 366 v-14 a22 22 0 0 1 44 0 v14', B, 2.6), P('M78 366 h64 v46 h-64 Z M110 382 v14', B, 2.6, W),
    tour(106, 522, .85), D(110, 572, 110, 622), P('M80 632 h40 l20 20 v58 h-60 Z M120 632 v20 h20', B, 2.6, W).replace('<path', '<path class="tirets"'),
    croix(110, 676, 1.5)])
schema = svg('stylo', (0, 20, 490, 710), traits, '<g aria-hidden="true">' + dit(84, 'Internet', 'vous êtes ici') + dit(222, 'DNS', 'nom résolu', VERT)
             + dit(388, 'HTTPS', 'connexion établie', VERT) + dit(522, 'Serveur web', 'il a répondu', VERT) + dit(674, 'Page demandée', 'erreur 404', R) + '</g>',
             f'class="dessin schema" role="img" aria-label="{lire('aria-label="(Schéma : .*?)"')}"')
page = tete(PERDU, '/', '404.html') + f"""<body class="compte-rendu">
<a class="saut" href="#contenu">Aller au contenu</a>
{FILTRE}
<main class="page" id="contenu">
<header class="titre">
<p class="kicker">{main_(re.sub('</?b>', '', lire('class="kicker">(.*?)</p>')))}</p>
<h1>{lire('<h1>(.*?)</h1>')}</h1>
<p>{lire('<p class="lead">(.*?)</p>')}</p>
</header>
<div class="cote">
<figure class="colle">
{schema}
</figure>
</div>
<div class="faits perdu">
<h2>{lire('<h2 class="reroute">(.*?)</h2>')}</h2>
<ul>{''.join(f'<li><a href="{a}">{b}</a></li>' for a, b in re.findall('<a class="btn.*?" href="(.*?)">(.*?)</a>', PERDU))}</ul>
<p>{lire('<p class="signal">(.*?)</p>')}</p>
</div>
</main>
""" + pied('/')
(SITE / '404.html').write_text(insec(page))
