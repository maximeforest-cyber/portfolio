"""Un grand dessin par compte rendu : où se passe le projet, et ce qui compte dedans.

SCHEMAS[page] = (hauteur, traits, textes, légende). Largeur : 490.
"""
import re
from math import cos, pi, sin

from dessin import *
from petits import I, V_, c, coche, croix, bonhomme, cadenas_, enveloppe_, loupe_, cloche_, fl

PALE = '#a3b3e2'


def S(x, y, s, col=B, z=22, w=600, a='middle'):
    return T(x, y, s, col, z, w, a)


def mis(nom, x, y, k):
    """Un petit dessin posé dans un grand, centré en x, y."""
    return f'<g transform="translate({x - 50*k:.1f} {y - 40*k:.1f}) scale({k})">{I[nom]}</g>'


def rond(x, y, l, h):
    """Le rond rouge au stylo, jamais tout à fait fermé."""
    return P(f'M{x-l*.7:.0f} {y-h*.8:.0f} C{x-l*1.25:.0f} {y-h*.2:.0f} {x-l*1.05:.0f} {y+h:.0f} {x:.0f} {y+h:.0f} C{x+l*1.2:.0f} {y+h:.0f} {x+l*1.2:.0f} {y-h:.0f} {x:.0f} {y-h:.0f} C{x-l*.5:.0f} {y-h:.0f} {x-l*.8:.0f} {y-h*.7:.0f} {x-l*.9:.0f} {y-h*.45:.0f}', R, 2.8)


# ------------------------------------------------ la maquette RIOCA, avec le projet repassé au stylo

def rioca(vif, traits='', textes='', sans=(), noms=True, coupe=()):
    """La maquette en pâle, et en bleu plein ce que touche le projet (vif)."""
    k = lambda n: B if n in vif else PALE
    li = lambda a, b, *q: L(*q, B if a in vif and b in vif else PALE) if a not in sans and b not in sans and a + '-' + b not in coupe else ''
    f = [li('net', 'r1', 215, 78, 155, 135), li('net', 'r2', 275, 78, 335, 135), li('r1', 'sw', 165, 188, 220, 222), li('r2', 'sw', 325, 188, 272, 222),
         li('sw', 'mur', 245, 255, 245, 290), li('mur', 'coeur', 245, 342, 245, 392), li('web', 'mur', 112, 318, 200, 318), li('base', 'mur', 290, 318, 378, 318),
         li('coeur', 'rdc', 205, 432, 90, 512), li('coeur', 'e1', 245, 432, 245, 512), li('coeur', 'e2', 285, 432, 400, 512),
         li('rdc', 'pc1', 80, 545, 80, 578), li('e1', 'pc2', 245, 545, 245, 578), li('e2', 'ad', 395, 545, 375, 580), li('e2', 'nas', 425, 545, 442, 590)]
    formes = dict(net=nuage(245, 55, .85, k('net')), r1=routeur(145, 160, .75, k('r1')), r2=routeur(345, 160, .75, k('r2')), sw=switch(243, 238, .56, k('sw')),
                  mur=mur(245, 317, .82, k('mur')), web=tour(85, 318, .72, k('web')), base=tour(398, 318, .72, k('base')), coeur=switch(243, 414, .95, k('coeur')),
                  rdc=switch(78, 530, .72, k('rdc')), e1=switch(243, 530, .72, k('e1')), e2=switch(408, 530, .72, k('e2')),
                  pc1=pc(80, 605, .72, k('pc1')), pc2=pc(245, 605, .72, k('pc2')), ad=tour(370, 612, .66, k('ad')), nas=nas(446, 612, .66, k('nas')))
    f += [v for n, v in formes.items() if n not in sans]
    t = [S(245, 62, 'Internet', k('net'), 21)]
    if noms:
        t += [S(80, 660, 'Rez-de-ch.', k('rdc'), 18, 400), S(245, 660, '1er étage', k('e1'), 18, 400), S(410, 672, '2e étage', k('e2'), 18, 400)]
    return 690, ''.join(f) + traits, ''.join(t) + textes


SCHEMAS = {}
SCHEMAS['maquette-rioca'] = (*rioca({'coeur', 'rdc', 'e1', 'e2', 'pc1', 'pc2', 'ad'},
    rond(243, 412, 86, 40), S(330, 384, 'le cœur', R, 21, 600, 'start') + S(20, 470, 'un VLAN', R, 20, 600, 'start') + S(20, 492, 'par service', R, 20, 600, 'start') + S(372, 566, 'AD', R, 20),
    {'web', 'base', 'nas', 'r2'}), 'Un switch cœur, un switch par étage, un VLAN par service et un domaine Windows.')
SCHEMAS['infra-site'] = (*rioca({'net', 'r1', 'sw', 'mur', 'coeur'},
    P('M14 226 H184 V404 H14 Z', R, 2.4).replace('<path', '<path class="tirets"') + L(204, 318, 178, 318) + L(120, 312, 66, 280) + L(120, 326, 66, 350) + switch(148, 320, .44, B, 4) + tour(48, 272, .6) + tour(48, 362, .6) + fl(178, 128, 208, 92, R, 2.8), S(97, 432, 'DMZ', R, 23) + S(148, 356, 'SwDmz', B, 18) + S(86, 392, 'serveurs web', B, 18, 400, 'start') + S(40, 158, 'NAT', R, 22) + S(326, 390, 'RIP v2', R, 21, 600, 'start') + S(302, 322, 'pare-feu', B, 21, 600, 'start'),
    {'r2', 'base', 'web'}), 'Le pare-feu sépare trois zones : le réseau local, la DMZ et Internet.')
SCHEMAS['archisite'] = (*rioca({'net', 'mur', 'web', 'base'},
    fl(290, 318, 372, 318, R, 2.8) + fl(200, 318, 114, 318, V_, 2.8) + cadenas_(84, 250, .62, V_),
    S(84, 392, 'site web', B, 21) + S(84, 416, 'HTTPS, FTPS', V_, 19, 400) + S(400, 392, 'base', B, 21) + S(400, 416, 'port 3306', R, 19, 400) + S(400, 438, 'seulement', R, 19, 400), coupe=('web-mur', 'base-mur')),
    'Le site et sa base sont dans deux DMZ séparées. Seul le serveur web parle à la base.')
SCHEMAS['glbp'] = (430,
    ''.join([L(215, 92, 155, 150), L(275, 92, 335, 150),
             nuage(245, 62, .95), routeur(145, 178, .9), routeur(345, 178, .9), pc(110, 372, .82), pc(380, 372, .82),
             P('M136 338 C190 290 300 262 334 212', V_, 3.4) + P('M328 224 l7 -14 l3 15', V_, 3.4), P('M354 338 C300 290 190 262 156 212', R, 3.4) + P('M152 226 l3 -16 l9 13', R, 3.4), switch(243, 282, .72)]),
    S(245, 70, 'Internet') + S(70, 134, 'RNET1', B, 21) + S(420, 134, 'RNET2', B, 21) + S(110, 422, 'PC-T1', V_, 21) + S(380, 422, 'PC-T2', R, 21),
    'Une seule adresse de passerelle, et les deux routeurs travaillent : ici, un client chacun.')
SCHEMAS['radius-8021x'] = (*rioca({'rdc', 'e1', 'pc1', 'pc2', 'ad', 'e2', 'coeur'},
    P('M120 590 C140 575 140 560 120 545', R, 3) + P('M128 545 l-9 0 l4 9', R, 3) + P('M95 500 C160 440 330 440 372 572', R, 3) + P('M364 562 l8 11 l5 -13', R, 3) + cadenas_(36, 605, .5, R),
    S(152, 575, '1', R, 24, 700) + S(150, 458, '2', R, 24, 700) + S(330, 612, 'NPS', R, 19), {'nas', 'base', 'web', 'r2'}),
    '1 : le PC donne son identité. 2 : le switch la fait vérifier par le serveur NPS, qui répond avec le bon VLAN.')
SCHEMAS['spanning-tree'] = (370,
    ''.join([P('M205 92 C160 140 110 190 84 232', V_, 4), P('M245 92 C248 140 243 190 245 232', V_, 4), P('M285 92 C330 140 380 190 406 232', V_, 4),
             P('M178 84 C110 110 60 170 50 232 M268 92 C286 140 282 190 270 232 M312 84 C380 110 430 170 440 232 M126 262 H196 M292 262 H360', R, 2.6).replace('<path', '<path class="tirets"'),
             switch(243, 74, 1), switch(78, 258, .8), switch(243, 258, .8), switch(408, 258, .8), croix(66, 176, .7), croix(283, 170, .7), croix(425, 176, .7), croix(161, 262, .7), croix(326, 262, .7)]),
    S(245, 26, 'Switch cœur : la racine') + S(78, 312, 'SwRDC', B, 20) + S(245, 312, 'Sw1E', B, 20) + S(408, 312, 'Sw2E', B, 20) + S(245, 352, 'en rouge : secours, bloqués', R, 20, 600),
    'En vert, les liens utilisés. Si l’un casse, un lien rouge prend le relais.')
SCHEMAS['nas-gpo'] = (*rioca({'coeur', 'rdc', 'e1', 'e2', 'pc1', 'pc2', 'ad', 'nas'},
    rond(446, 612, 42, 34) + P('M412 588 C340 480 300 560 278 590', R, 3) + P('M279 576 l-2 15 l14 -5', R, 3), S(450, 562, 'RAID 1', R, 18, 600, 'start') + S(326, 436, 'GPO : lecteurs,', R, 20, 600, 'start') + S(366, 460, 'fond d’écran', R, 20, 600, 'start'), {'web', 'base', 'r2'}),
    'Les fichiers sont sur le NAS ; les GPO du domaine branchent les lecteurs sur les postes.')


# L'audit suit la lecture : e = visible seulement pendant ces parties (0 = avant le compte rendu, et au téléphone).
def cadran():
    pt = lambda v, r: (245 - r * cos(pi * v / 100), 270 - r * sin(pi * v / 100))
    e = lambda etats, x: f'<g class="e {" ".join(f"e{n}" for n in etats)}">{x}</g>'
    arc = lambda v, w, c_: (lambda a, b: P(f'M{a[0]:.0f} {a[1]:.0f} A172 172 0 0 1 {b[0]:.0f} {b[1]:.0f}', c_, 9))(pt(v, 172), pt(w, 172))
    trait = lambda v, r, q, c_, w=2.6: P('M{:.0f} {:.0f} L{:.0f} {:.0f}'.format(*pt(v, r), *pt(v, q)), c_, w)
    def aiguille(v, c_, w=5):
        (a, b), (x, y) = pt(v, 26), pt(v, 146)
        return fl(round(a), round(b), round(x), round(y), c_, w, 13)
    nombre = lambda v, c_: (lambda q: S(round(q[0]), round(q[1]) + 9, str(v), c_, 30, 700))(pt(v, 208))
    fixe = (arc(1, 24, V_) + arc(26, 49, B) + arc(51, 74, B) + arc(76, 99, R) + ''.join(trait(v, 156, 188, B) for v in (0, 25, 50, 75, 100))
            + trait(59, 140, 192, N, 2.4).replace('<path', '<path class="tirets"') + c(245, 270, 13, B, 3, W))
    # les règles déclenchées : une barre par audit
    barre = lambda y, n, c_: P(f'M150 {y} h{n * 7} v22 h{-n * 7} Z', c_, 2.4, W) + P(''.join(f'M{150 + 14 * i + 4} {y + 20} l10 -18 ' for i in range(n // 2)), c_, 1.6)
    ligne = lambda y, d, n, c_: (barre(y, n, c_), S(138, y + 18, d, B, 19, 400, 'end') + S(160 + n * 7, y + 19, str(n), c_, 23, 700, 'start'))
    a, b, z = ligne(372, '12 nov.', 34, R), ligne(410, '20 nov.', 28, B), ligne(448, '4 déc.', 19, V_)
    un, deux, tout = (2, 3), (4, 5), (0, 6)
    traits = (fixe + e(un, aiguille(85, R)) + e(deux, aiguille(85, PALE, 3) + aiguille(43, B)) + e(tout, aiguille(85, PALE, 3) + aiguille(43, PALE, 3) + aiguille(30, V_, 6))
              + e(un + deux + tout, a[0]) + e(deux + tout, b[0]) + e(tout, z[0]))
    q = pt(59, 206)
    textes = (S(52, 300, '0', B, 20, 400) + S(438, 300, '100', B, 20, 400) + S(round(q[0]) + 4, round(q[1]) - 2, 'objectif : 59', N, 18, 400, 'start')
              + e(un + deux + tout, nombre(85, R)) + e(deux + tout, nombre(43, B)) + e(tout, nombre(30, V_)) + e(un + deux + tout, S(245, 350, 'Règles déclenchées', B, 21))
              + e(un + deux + tout, a[1]) + e(deux + tout, b[1]) + e(tout, z[1]))
    return 480, traits, textes, [
        'La note de risque PingCastle, de 85 à 30 sur 100 en trois audits. Plus c’est bas, mieux c’est.',
        'Avant de commencer : une autorisation signée et un instantané du serveur.',
        'Premier audit : 85 sur 100. Ce sont les comptes d’administration qui fixent la note.',
        '34 règles déclenchées, dont 18 qui coûtent des points.',
        'Après les premières corrections, l’audit intermédiaire donne 43.',
        'À 43, une nouvelle règle est apparue, à cause de nos propres corrections.',
        'Contre-audit : 30 sur 100, sous l’objectif de 59.']


SCHEMAS['audit-ad'] = cadran()


# état 0 = tout ; état N = la partie N du compte rendu
def etat(etats, x):
    return f'<g class="e {" ".join(f"e{n}" for n in etats)}">{x}</g>'


def superviz():
    tous = {'net', 'r1', 'r2', 'sw', 'mur', 'coeur', 'rdc', 'e1', 'e2', 'web', 'base', 'pc1', 'pc2', 'ad', 'nas'} - {'pc1', 'pc2'}
    ok = ''.join(coche(x, y, .55) for x, y in ((190, 142), (390, 142), (292, 222), (196, 296), (118, 290), (122, 494), (287, 494), (446, 494), (396, 584), (474, 582)))
    ecran = P('M366 368 h112 v66 h-112 Z', B, 2.8, W) + P('M376 414 l16 -14 l14 8 l18 -24 l16 12 l26 -16', V_, 2.8) + P('M422 434 v12 M402 447 h40', B, 2.8)
    lien = P('M310 412 C330 402 345 400 364 402', R, 2.8).replace('<path', '<path class="tirets"')
    base_ko = L(290, 318, 378, 318, PALE) + tour(398, 318, .72, PALE) + croix(334, 318, 1)
    h, traits, textes = rioca(tous, sans=('base',))
    suivi, coupee = (0, 3, 4, 6), (5,)
    traits += (etat((1, 2, 7) + suivi, L(290, 318, 378, 318) + tour(398, 318, .72)) + etat(suivi, coche(432, 292, .55)) + etat(suivi + coupee, ok) + etat(coupee, base_ko)
               + etat((0, 2, 3, 4, 5, 6, 7), ecran) + etat((0, 3, 4, 5, 6), lien) + etat((7,), croix(422, 400, 1.5)) + etat((4, 5), enveloppe_(470, 463, .5)))
    textes += etat((0, 2, 3, 4, 5, 6, 7), S(416, 470, 'Zabbix', R, 22)) + etat(coupee, S(440, 262, 'lien coupé', R, 20))
    return h, traits, textes, [
        'Un seul serveur, Zabbix, surveille les serveurs, les switchs, les routeurs et le pare-feu.',
        'La maquette de RIOCA avant le projet : une panne ne prévient personne.',
        'Le serveur Zabbix, seul dans son VLAN, derrière le switch cœur.',
        'Chaque serveur et chaque équipement réseau est suivi.',
        'Un seuil dépassé, et le bon technicien reçoit un e-mail.',
        'Le test : on coupe le lien vers une DMZ. Un seul problème s’affiche.',
        'Toute interface coupée reste maintenant suivie.',
        'La limite : si Zabbix s’arrête, plus personne ne surveille.']


SCHEMAS['superviz'] = superviz()


def proxy():
    h, traits, textes = rioca({'net', 'r1', 'sw', 'mur', 'coeur', 'e1', 'pc2'}, sans=('base', 'web', 'r2', 'e2', 'ad', 'nas', 'rdc', 'pc1'), noms=False)
    tour_ = tour(425, 412, .95)
    monte = fl(268, 582, 268, 444, V_, 3)
    devie = fl(304, 410, 392, 410, V_, 3)
    sort = P('M404 376 C390 340 340 322 296 320', V_, 3) + P('M308 312 l-13 8 l12 9', V_, 3) + P('M272 288 C300 230 292 140 268 92', V_, 3) + P('M266 106 l1 -15 l12 9', V_, 3)
    bloque = P('M392 432 C350 480 330 520 284 590', R, 3) + P('M286 574 l-3 17 l15 -8', R, 3)
    avec = (0, 2, 3, 4, 5, 6, 7)
    traits += (etat(avec, tour_ + monte + devie) + etat((0, 2, 3, 5, 6, 7), sort) + etat((0, 4, 6), bloque + croix(345, 505, .9)) + etat((3,), cadenas_(470, 372, .7, V_)))
    textes += (etat(avec, S(425, 470, 'proxy', R, 23)) + etat((2,), S(20, 420, 'déviation', R, 21, 600, 'start') + S(20, 444, 'vers le proxy', R, 21, 600, 'start'))
               + etat((4,), S(358, 540, 'page de blocage', R, 20, 600, 'start')) + etat((0, 6), S(358, 540, 'site interdit', R, 20, 600, 'start')) + etat((0,), S(330, 200, 'site autorisé', V_, 20, 600, 'start'))
               + etat((3,), S(330, 200, 'HTTPS déchiffré', V_, 20, 600, 'start') + S(330, 224, 'au passage', V_, 20, 600, 'start'))
               + etat((5,), S(300, 612, 'GPO : navigateurs', R, 20, 600, 'start') + S(300, 636, 'réglés', R, 20, 600, 'start')) + etat((6,), S(300, 636, 'proxy ignoré', B, 20, 600, 'start')))
    textes += S(245, 660, 'poste', B, 20)
    return h, traits, textes, [
        'Le poste ne règle rien : le switch cœur envoie son trafic web au proxy, qui laisse passer ou bloque.',
        'Avant : les postes sortent sur Internet sans aucun filtrage.',
        'Le switch cœur dévie le web vers le proxy, qui sort à la place du poste.',
        'Le proxy déchiffre le HTTPS pour pouvoir le filtrer.',
        'Site interdit : le poste reçoit une page qui explique pourquoi.',
        'En plus de la déviation, une GPO règle les navigateurs.',
        'Le test : un programme qui ignore le proxy est filtré quand même.',
        'Le trafic du poste au proxy, puis à Internet.']


SCHEMAS['proxy'] = proxy()

# ------------------------------------------------ les projets hors maquette

SCHEMAS['mac-flooding'] = (430,
    ''.join([L(245, 262, 245, 300), L(185, 340, 110, 370), L(305, 340, 380, 370), mis('attaque', 90, 72, 1.1), switch(243, 225, 1), switch(243, 322, 1),
             ''.join(fl(x, y, x + 24, y + 28, R, 2.8, 8) for x, y in ((130, 92), (160, 124), (190, 156), (118, 128), (148, 160))), tour(80, 372, .8), pc(405, 372, .85),
             P('M330 96 h130 v84 h-130 Z M330 118 h130 M330 138 h130 M330 158 h130 M395 118 v62', B, 2.2, W)]),
    S(142, 60, 'Kali', B, 23, 600, 'start') + S(395, 88, 'table MAC', B, 20) + S(395, 206, 'pleine', R, 23, 700) + S(80, 428, 'serveur FTP', B, 19) + S(405, 428, 'client', B, 19),
    'Schéma simplifié. Des milliers de fausses adresses remplissent la table : le switch envoie alors à tout le VLAN les trames dont il ne connaît plus la destination.')
SCHEMAS['glpi'] = (420,
    ''.join([nuage(245, 130, 1.75), tour(245, 130, 1.1), pc(130, 340, 1.1), P('M180 306 C220 280 236 240 243 196', R, 3) + P('M234 210 l10 -15 l7 16', R, 3), mis('inventaire', 385, 310, 1)]),
    S(300, 118, 'GLPI', B, 26, 700, 'start') + S(300, 144, 'sous Ubuntu', B, 18, 400, 'start') + S(84, 66, 'Azure', B, 24) + S(385, 378, 'inventaire', R, 21) + S(130, 402, 'Windows 11 et GLPI Agent', B, 20),
    'Le poste envoie seul son inventaire au serveur : composants et 119 logiciels.')
SCHEMAS['nextcloud'] = (420,
    ''.join([L(205, 172, 110, 250), L(290, 172, 380, 250), tour(245, 105, 1.35), pc(95, 300, 1), mis('telephone', 390, 300, 1), mis('dossier', 390, 80, .9), P('M298 92 H346', B), cadenas_(245, 142, .62, V_)]),
    S(28, 60, 'Ubuntu Server', B, 21, 600, 'start') + S(28, 86, 'et Nextcloud', B, 21, 600, 'start') + S(95, 362, 'poste', B, 20) + S(390, 362, 'téléphone', B, 20) + S(245, 402, 'nextcloud.centrecall.local', R, 21),
    'Les fichiers restent dans l’entreprise ; un nom interne remplace l’adresse IP.')
SCHEMAS['intranet-web-ftp'] = (420,
    ''.join([P('M150 30 h190 v150 h-190 Z', B, 2.4, W).replace('<path', '<path class="tirets"'), tour(245, 108, 1.15), pc(110, 320, 1), bonhomme(330, 318, 1), bonhomme(385, 318, 1), bonhomme(440, 318, 1),
             fl(214, 158, 128, 268, V_, 2.8), fl(276, 158, 366, 268, R, 2.8)]),
    S(356, 62, 'une VM', B, 20, 600, 'start') + S(356, 86, 'Hyper-V', B, 20, 400, 'start') + S(80, 222, 'site web', V_, 21) + S(410, 222, 'FTP', R, 21) + S(110, 384, 'salariés', B, 20) + S(385, 384, 'groupe devs', B, 20),
    'Un seul serveur, deux services : le site pour les salariés, le dépôt des fichiers réservé aux développeurs.')
SCHEMAS['utilisateurs-active-directory'] = (420,
    ''.join([P('M245 150 V196 M60 236 V196 H430 V236 M183 196 V236 M306 196 V236'), tour(245, 92, 1.15)] + [bonhomme(x, 262, 1.15) for x in (60, 183, 306, 430)] + [mis('dossier', x, 366, .5) for x in (60, 183, 306, 430)]),
    S(300, 84, 'contrôleur', B, 21, 600, 'start') + S(300, 108, 'de domaine', B, 21, 600, 'start') + ''.join(S(x, 314, n, B, 19) + S(x, 336, q, R, 19, 400) for x, n, q in ((60, 'accueil', '3'), (183, 'compta', '20'), (306, 'commun.', '20'), (430, 'direction', '7')))
    + S(245, 412, 'un dossier commun par service', R, 20),
    '50 utilisateurs, 4 services : chacun ne voit que son dossier et celui de son service.')
SCHEMAS['scripts-gpo'] = (420,
    ''.join([L(150, 110, 330, 110), tour(105, 105, 1.15), pc(385, 110, 1.1), mis('dossier', 245, 100, .55), mis('deux-heures', 90, 300, 1.05), mis('sauvegarde', 90 + 78, 300, .6), mis('minuit', 330, 300, 1.05), mis('arret', 412, 300, .6)]),
    S(105, 182, 'serveur', B, 20) + S(385, 182, 'poste', B, 20) + S(245, 70, 'P:', R, 23, 700) + S(110, 372, '2 h du matin', R, 21) + S(110, 396, 'sauvegarde', B, 20, 400) + S(362, 372, 'minuit', R, 21) + S(362, 396, 'extinction', B, 20, 400),
    'Les lecteurs se branchent seuls, la sauvegarde et l’extinction se lancent à heure fixe.')
SCHEMAS['serveur'] = (430,
    ''.join([P('M150 40 h190 v330 h-190 Z M340 40 l34 -22 v330 l-34 22 M150 40 l34 -22 h190', B, 3, W), mis('composants', 222, 110, .95), mis('barrette', 250, 196, .95), mis('ethernet', 222, 268, .62), P('M176 312 h128 v40 h-128 Z', B, 2.6, W), c(222, 332, 12), c(222, 332, 2),
             fl(120, 98, 170, 104, R, 2.4), fl(120, 206, 186, 200, R, 2.4), fl(120, 340, 170, 334, R, 2.4), fl(396, 268, 262, 268, R, 2.4)]),
    S(16, 90, 'processeur', R, 20, 600, 'start') + S(16, 114, '2 cœurs', B, 19, 400, 'start') + S(16, 200, 'mémoire', R, 20, 600, 'start') + S(16, 224, '2 Go', B, 19, 400, 'start') + S(16, 332, 'disque', R, 20, 600, 'start') + S(16, 356, '250 Go', B, 19, 400, 'start')
    + S(400, 262, 'réseau', R, 20, 600, 'start') + S(400, 286, '1 Gb/s', B, 19, 400, 'start') + S(245, 414, 'HP ProLiant ML110 G6', B, 21),
    'Démonté, inventorié, remonté : il a redémarré.')

SCHEMAS['sitedepoche'] = (460,
    ''.join([nuage(292, 196, 1.62), tour(240, 212, .8), bonhomme(48, 66, 1.1), bonhomme(48, 320, 1.1),
             fl(80, 84, 188, 176, V_, 3), P('M80 316 L112 292', R, 3), P('M138 272 L192 230', V_, 3) + P('M179 232 l14 -3 l-5 13', V_, 3), cadenas_(125, 282, .8, R),
             L(276, 212, 334, 212), mis('base', 362, 210, .66), P('M362 250 V316', V_, 3) + P('M355 304 l7 13 l8 -12', V_, 3), mis('sauvegarde', 362, 354, .85)]),
    S(48, 122, 'visiteur', B, 20) + S(48, 378, 'client', B, 20) + S(292, 84, 'Cloudflare', B, 23) + S(240, 160, 'le site', B, 20) + S(362, 172, 'la base', B, 20)
    + S(134, 334, 'code par', R, 20, 600, 'start') + S(134, 358, 'e-mail', R, 20, 600, 'start') + S(362, 418, 'copie chaque lundi', V_, 20),
    'Le visiteur lit le site. Le client doit prouver qui il est avant de le modifier, et la base est copiée chaque semaine.')

# ------------------------------------------------ les deux homelabs

ETAPES = [('Ubuntu, SSH', 'terminal'), ('Le socle', 'bouclier'), ('Accès distant', 'cle'), ('Audit DNS', 'courrier-sur'), ('Audit web', 'https'),
          ('Historique', 'base'), ('Surveillance', 'cloche'), ('Rapports', 'enonce'), ('IA locale', 'carte'), ('Conteneurs', 'conteneurs')]
I['cloche'] = cloche_(50, 42, 1.5)


def labo(n):
    f, t = [tour(245, 62, 1.05), P('M20 128 H470', B, 2)], [S(300, 48, 'l’ancien PC', B, 22, 600, 'start'), S(300, 74, 'de jeu', B, 22, 600, 'start')]
    for i, (nom, d) in enumerate(ETAPES, 1):
        x, y = 80 + (i - 1) % 3 * 165, 185 + (i - 1) // 3 * 130
        if i == 10:
            x = 245
        f.append(mis(d, x, y, .82))
        if i == n:
            f.append(rond(x, y + 16, 90 if i == 10 else 76, 62))
        lien = f'homelab-etape-{i}.html'
        t.append(f'<a href="{lien}" aria-label="Étape {i} : {nom}"' + (' aria-current="page"' if i == n else '') + f'><rect class="zone" x="{x-76}" y="{y-44}" width="152" height="118"/>{S(x, y + 58, f"{i}. {nom}", R, 20, 700 if i == n else 600)}</a>')
    return 660, ''.join(f), ''.join(t)


SCHEMAS['homelab'] = (*labo(0), 'Dix étapes, une fiche chacune. Cliquez sur une étape pour la lire.')
for i in range(1, 11):
    SCHEMAS[f'homelab-etape-{i}'] = (*labo(i), f'Étape {i} sur 10. Cliquez sur une autre étape pour y aller.')


def si(n):
    """n = 1 ou 2 : l'état du labo à cette étape ; 0 : aujourd'hui. En pâle, ce qui n'est pas encore là."""
    pf = PALE if n == 1 else B
    zones = (('mgmt', 71, 'gestion'), ('SRV', 187, 'serveurs'), ('CLI', 303, 'postes'), ('DMZ', 419, 'exposé'))
    f = [P('M14 118 h462 v372 h-462 Z', B, 2.8, W), nuage(245, 48, .7, pf), L(245, 70, 245, 172, pf), mur(245, 206, 1.05, pf)]
    t = [S(245, 55, 'Internet', pf, 20), S(28, 146, 'Tour « labo »', B, 21, 600, 'start'), S(336, 200, 'OPNsense', pf, 22, 600, 'start'), S(336, 224, 'refus par défaut', PALE if n == 1 else R, 19, 400, 'start')]
    for nom, x, quoi in zones:
        f += [L(245, 241, x, 296, pf), P(f'M{x-50} 298 h100 v104 h-100 Z', pf, 2.4, W)]
        t += [S(x, 392, nom, pf, 21, 700), S(x, 426, quoi, pf, 18, 400)]
    f += [tour(187, 336, .55, PALE), pc(303, 336, .62, PALE), tour(419, 336, .55, PALE), portable(71, 340, .5, pf)]
    if n == 1:
        f += [rond(86, 139, 66, 22), re.sub('<text.*?</text>', '', mis('vm', 70, 206, .8))]
        t += [S(72, 262, 'VM de test', B, 20), S(245, 466, 'étape 1 : les machines virtuelles', R, 21)]
    elif n == 2:
        f.append(rond(247, 206, 78, 50)); t.append(S(245, 466, 'étape 2 : 4 zones isolées', R, 21))
    else:
        t.append(S(245, 466, 'à venir : AD, durcissement, Wazuh', R, 21))
    return 505, ''.join(f), ''.join(t)


SCHEMAS['homelab-si'] = (*si(0), 'Un petit réseau d’entreprise dans une seule tour. En pâle, les machines à venir.')
SCHEMAS['homelab-si-etape-1'] = (*si(1), 'À l’étape 1, la tour sait créer des machines virtuelles. En pâle, la suite prévue.')
SCHEMAS['homelab-si-etape-2'] = (*si(2), 'Un pare-feu au milieu : tout ce qui n’est pas autorisé est refusé. En pâle, les futures machines, remplacées par des VM de test pour les essais.')
