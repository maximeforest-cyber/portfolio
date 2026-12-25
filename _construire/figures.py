"""Les deux figures faites à l'origine dans un logiciel de dessin, refaites au stylo.

Chacune a deux tracés : large pour l'ordinateur, étroit pour le téléphone.
Les mots sont ceux des images d'origine ; ce qui y est flouté n'est pas écrit.
"""
import math
import random

from croquis import B, F, N, R, _ligne, boite, ecrire, pointe, trace
from dessin import mur, pc, switch, tour

V = '#106a3e'
O = '#e08a1e'


class Dessin:
    def __init__(self, w, h, cls, dire):
        self.w, self.h, self.cls, self.dire = w, h, cls, dire
        self.traits, self.mots, self.g = '', '', random.Random(w * h)

    def forme(self, s):
        self.traits += s

    def cadre(self, x, y, w, h, fort=0, col=B):
        self.traits += boite(x, y, w, h, col, 3 if fort else 2, '#fff')

    def zone(self, x, y, w, h):
        self.traits += boite(x, y, w, h, B, 1.6, '#fff', dep=5)

    def lien(self, pts, col=B, ep=2.2, secours=0, fleche=0):
        d = _ligne(self.g, *pts[0], *pts[1]) if len(pts) == 2 else 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
        self.traits += trace(d, col, ep, cls='tirets' if secours else '')
        if fleche:
            (a, b), (x, y) = pts[-2:]
            self.traits += pointe(x, y, math.atan2(y - b, x - a), 11, col, 2.4)

    def bloque(self, x, y):
        self.traits += f'<path d="M{x-7} {y+1} C{x-8} {y-8} {x+7} {y-9} {x+7} {y} C{x+8} {y+8} {x-6} {y+9} {x-7} {y+1} Z" fill="{O}" stroke="{O}" stroke-width="1.5"/>'

    def mot(self, x, y, s, z=17, gras=400, col=N, a='start', maxi=None):
        self.mots += ecrire(x, y, s, z, gras, col, a, maxi)

    def bloc(self, x, y, lignes, z=17, pas=21, a='start', maxi=None):
        """Un titre en bleu, puis ses lignes."""
        for i, s in enumerate(lignes):
            self.mot(x, y + i * pas + 3 * (i > 0), s, z + 3 if i == 0 else z, 400 if i else 700, N if i else B, a, maxi)

    def svg(self):
        return (f'<svg class="dessin {self.cls}" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{self.dire}">'
                f'{F}{self.traits}</g>{self.mots}</svg>')


# ------------------------------------------------------------ 802.1X, fig. 1
ACTEURS = [('Poste client', 'Supplicant', 'Windows, PEAP'), ("Switch d'accès", 'Authentificateur', 'SWRDC / SW1ER'), ('srv-ad-rioca', 'NPS (RADIUS)', 'AD : groupe → VLAN')]
ECHANGES = [('identité EAP', 'port ouvert'), ('RADIUS UDP 1812', 'Accept + VLAN')]


def radius(dire):
    d = Dessin(780, 226, 'large', dire)
    d.mot(8, 26, "Le port ne s'ouvre qu'après l'accord du serveur NPS", 23, 700, B)
    for i, a in enumerate(ACTEURS):
        x = 8 + i * 292
        d.cadre(x, 60, 178, 104, i == 2, R if i == 2 else B)
        for j, s in enumerate(a):
            d.mot(x + 89, 90 + j * 28, s, 19 if j else 22, 400 if j else 700, N if j else B, 'middle')
    for i, (aller, retour) in enumerate(ECHANGES):
        x = 190 + i * 292
        d.lien([(x, 97), (x + 104, 97)], R, fleche=1)
        d.lien([(x + 104, 131), (x, 131)], V, fleche=1)
        d.mot(x + 53, 86, aller, 18, 400, R, 'middle', 106)
        d.mot(x + 53, 154, retour, 18, 400, V, 'middle', 106)
    d.mot(390, 208, "Avant l'accord de NPS, seul le trafic EAPOL traverse le port.", 20, 400, N, 'middle')

    e = Dessin(350, 540, 'etroit', dire)
    e.mot(4, 24, "Le port ne s'ouvre qu'après", 22, 700, B)
    e.mot(4, 50, "l'accord du serveur NPS", 22, 700, B)
    for i, a in enumerate(ACTEURS):
        y = 74 + i * 156
        e.cadre(65, y, 220, 94, i == 2, R if i == 2 else B)
        for j, s in enumerate(a):
            e.mot(175, y + 28 + j * 26, s, 19 if j else 22, 400 if j else 700, N if j else B, 'middle')
    for i, (aller, retour) in enumerate(ECHANGES):
        y = 171 + i * 156
        e.lien([(150, y), (150, y + 55)], R, fleche=1)
        e.lien([(200, y + 55), (200, y)], V, fleche=1)
        e.mot(138, y + 34, aller, 18, 400, R, 'end')
        e.mot(212, y + 34, retour, 18, 400, V)
    e.mot(175, 510, "Avant l'accord de NPS, seul", 19, 400, N, 'middle')
    e.mot(175, 533, 'le trafic EAPOL traverse le port.', 19, 400, N, 'middle')
    return d.svg() + e.svg()


# ------------------------------------------------------------ Spanning Tree, fig. 1
ETAGES = [('2e étage : serveurs', 'Sw2E', ('Catalyst 2960-X',), ('Hyper-V : SRV-AD-RIOCA', 'AD, DNS, RADIUS (NPS),', 'AD CS ; autre VM : TFTP', 'VLAN 100 SRV'), 'Gi1/1/1', 'Gi1/0/25', 'Gi1/0/22', 'Gi1/0/24'),
          ('1er étage', 'Sw1E', ('Catalyst 2960-X', 'client RADIUS', '802.1X'), ('Postes 1er étage', 'VLAN 10 Compta, 50 RD', 'VLAN 60 IT, 80 DIRRH'), 'Gi1/1/2', 'Gi1/0/25', 'Gi1/0/23', 'Gi1/0/24'),
          ('Rez-de-chaussée', 'SwRDC', ('Catalyst 2960 Plus', 'client RADIUS', '802.1X'), ('Postes RDC', 'VLAN 20 Fabric, 30 Garage', 'VLAN 40 Livraison'), 'Te1/1/3', 'Gi0/1', 'Gi1/0/24', 'Fa0/24')]
COEUR = ('SW_COEUR_GRP3', 'Catalyst 3650, niveau 3', 'passerelles VLAN .254', 'routage inter-VLAN, RIP v2')
LEGENDE = [('Cuivre (Ethernet)', B, 2.2, 0), ('Fibre principale (trunk)', R, 3, 0), ('Fibre de secours entre étages', R, 2.4, 1), ('Cuivre de secours vers le cœur', V, 2.4, 1)]


def legende(d, x, y, pas=25):
    for i, (s, col, ep, sec) in enumerate(LEGENDE):
        d.lien([(x, y + i * pas - 5), (x + 44, y + i * pas - 5)], col, ep, sec)
        d.mot(x + 56, y + i * pas, s, 17)
    d.bloque(x + 22, y + 4 * pas - 5)
    d.mot(x + 56, y + 4 * pas, 'Port bloqué par STP', 17)


def etoile(dire):
    d = Dessin(880, 690, 'large', dire)
    d.mot(6, 30, 'Schéma réseau RIOCA', 24, 700, B)
    d.mot(6, 54, 'Groupe 3, siège', 18)
    for i in range(3):
        d.zone(330, 14 + i * 226, 542, 206)
    # le cœur et le pare-feu
    d.lien([(110, 170), (110, 312)])
    d.forme(mur(110, 138, .78))
    d.mot(110, 100, 'Zyxel USG Flex 500', 18, 700, B, 'middle')
    d.mot(118, 188, 'P1 sfp', 16)
    d.mot(102, 304, 'Te1/1/4', 16, a='end')
    haut = [117, 343, 569]
    ici = [[(190, 318), (212, 324)], [(222, 335), (222, 357)], [(214, 362), (186, 366)]]
    la = [[(424, 100), (424, 128)], [(424, 334), (424, 357)], [(424, 556), (424, 584)]]
    for i in range(3):
        d.lien([ici[i][0], la[i][0]], R, 3)
        d.lien([ici[i][1], la[i][1]], V, 2.4, 1)
    d.lien([(505, 140), (505, 330)], R, 2.4, 1)
    d.lien([(505, 366), (505, 556)], R, 2.4, 1)
    d.forme(switch(160, 346, 1))
    d.bloc(6, 432, COEUR)
    d.mot(6, 518, 'pont racine STP (priorité', 17, 400, V)
    d.mot(6, 539, '4096), Rapid-PVST', 17, 400, V)
    for x, y, s, a, c in [(180, 304, 'Gi1/1/1', 'end', R), (262, 298, 'Gi1/0/22', 'start', V), (300, 328, 'Gi1/1/2', 'end', R), (240, 376, 'Gi1/0/23', 'start', V),
                          (272, 402, 'Te1/1/3', 'start', R), (196, 402, 'Gi1/0/24', 'end', V),
                          (408, 88, 'Gi1/0/25', 'end', R), (426, 162, 'Gi1/0/24', 'start', V), (408, 326, 'Gi1/0/25', 'end', R), (408, 382, 'Gi1/0/24', 'end', V),
                          (426, 532, 'Gi0/1', 'start', R), (408, 608, 'Fa0/24', 'end', V),
                          (520, 164, 'Gi1/0/27', 'start', R), (514, 296, 'Gi1/0/27', 'start', R), (514, 392, 'Gi1/0/28', 'start', R), (520, 530, 'Gi0/2', 'start', R)]:
        d.mot(x, y, s, 16, 400, c, a)
    for i, (nom, sw, modele, poste, *_) in enumerate(ETAGES):
        y = haut[i]
        d.lien([(552, y), (756, y)])
        d.forme(switch(484, y, .98))
        d.forme(tour(780, y - 14, .72) if i == 0 else pc(780, y - 12, .78))
        d.mot(862, 14 + i * 226 + 26, nom, 20, 700, B, 'end')
        if i == 0:
            d.mot(570, y - 9, 'Gi1/0/1', 16)
        d.bloc(584, y + 24, (sw, *modele), 16, 20)
        d.bloc(780, y + 40, poste, 16, 19, 'middle', 176)
    for x, y in [(406, 143), (505, 157), (406, 357), (406, 575), (505, 525)]:
        d.bloque(x, y)
    legende(d, 8, 574)

    e = Dessin(350, 1220, 'etroit', dire)
    e.mot(4, 26, 'Schéma réseau RIOCA', 23, 700, B)
    e.mot(4, 50, 'Groupe 3, siège', 18)
    e.lien([(160, 112), (264, 112)])
    e.forme(mur(300, 112, .7))
    e.mot(346, 78, 'Zyxel USG Flex 500', 16, 700, B, 'end')
    e.mot(260, 102, 'P1 sfp', 15, a='end')
    e.mot(166, 132, 'Te1/1/4', 15)
    e.bloc(100, 164, (*COEUR, 'pont racine STP (priorité 4096),', 'Rapid-PVST'), 16, 20)
    voies = [(68, 82), (40, 54), (12, 26)]          # le rouge puis le vert de chaque étage
    hauts, tailles = [284, 560, 844], [264, 272, 262]
    fils = [(y + 60, y + 86) for y in hauts]
    for (r, v), (a, b) in zip(voies, fils):         # hors des cadres
        e.lien([(r, 130), (r, a), (96, a)], R, 3)
        e.lien([(v, 130), (v, b), (96, b)], V, 2.4, 1)
    e.forme(switch(74, 112, 1.2, n=8))
    for i, (nom, sw, modele, poste, a, b, c, f) in enumerate(ETAGES):
        y, (ya, yb) = hauts[i], fils[i]
        e.zone(96, y, 250, tailles[i])
        e.lien([(96, ya), (128, ya)], R, 3)
        e.lien([(96, yb), (128, yb)], V, 2.4, 1)
        e.forme(switch(174, ya + 13, .78))
        e.bloque(112, yb)
        z = yb + 34
        e.mot(106, y + 25, nom, 19, 700, B)
        e.mot(106, z, f'{sw}, {modele[0]}', 17, 700, B, maxi=228)
        if modele[1:]:
            z += 21
            e.mot(106, z, ' '.join(modele[1:]), 16)
        e.mot(106, z + 21, f'fibre du cœur, {a} : {b}', 16, 400, R, maxi=228)
        e.mot(106, z + 42, f'secours, {c} : {f}', 16, 400, V, maxi=228)
        z += 68
        e.mot(106, z, ('Gi1/0/1 : ' if i == 0 else '') + poste[0], 17, 700, B, maxi=228)
        for k, q in enumerate(poste[1:], 1):
            e.mot(106, z + 20 * k, q, 16)
    # la fibre entre étages longe le bord droit
    y0, y1, y2 = (f[0] + 13 for f in fils)
    for a, b, haut, bas, dy in ((y0, y1 - 12, 'Gi1/0/27', 'Gi1/0/27', -7), (y1 + 12, y2, 'Gi1/0/28', 'Gi0/2', 20)):
        e.lien([(228, a), (334, a), (334, b), (228, b)], R, 2.4, 1)
        e.mot(262, a + dy, haut, 15, 400, R)
        e.mot(262, b - 7, bas, 15, 400, R)
    e.bloque(243, y0)
    e.bloque(243, y2)
    legende(e, 6, 1132, 21)
    return d.svg() + e.svg()


FIGURES = {'radius-8021x-01': radius, 'spanning-tree-01': etoile}
