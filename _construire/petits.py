"""Les petits dessins au stylo semés sur toutes les pages (cadre de 100 sur 80)."""
import re
from dessin import *

V_ = '#106a3e'


def c(x, y, r, col=B, w=2.6, f='none'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{col}" stroke-width="{w}" fill="{f}"/>'


def coche(x, y, k=1, col=V_):
    return P(f'M{x-8*k} {y} L{x-2*k} {y+8*k} L{x+12*k} {y-11*k}', col, 3.4)


def croix(x, y, k=1):
    return P(f'M{x-8*k} {y-8*k} L{x+8*k} {y+8*k} M{x+8*k} {y-9*k} L{x-9*k} {y+8*k}', R, 3.4)


def page_(x=26, y=8, w=48, h=64):
    return P(f'M{x} {y} h{w-12} l12 12 v{h-12} h{-w} Z M{x+w-12} {y} v12 h12', f=W)


def lignes(x, y, n, w=28, pas=10, col=B):
    return P(''.join(f'M{x} {y+i*pas} h{w if i < n-1 else w*.6:.0f} ' for i in range(n)), col, 2)


def ecran(x=12, y=8, w=76, h=52):
    return P(f'M{x} {y} h{w} v{h} h{-w} Z M{x+w/2-7} {y+h} l-3 9 M{x+w/2+7} {y+h} l3 9 M{x+w/2-22} {y+h+10} h44', f=W)


def cadenas_(x, y, k=1, col=B):
    return (P(f'M{x-9*k} {y-2*k} v{-9*k} a{9*k} {9*k} 0 0 1 {18*k} 0 v{9*k}', col)
            + P(f'M{x-15*k} {y-2*k} h{30*k} v{23*k} h{-30*k} Z', col, f=W) + c(x, y+7*k, 3*k, col, 2.2) + P(f'M{x} {y+10*k} v{5*k}', col, 2.4))


def bonhomme(x, y, k=1, col=B):
    return c(x, y-12*k, 8*k, col, 2.6, W) + P(f'M{x-16*k} {y+18*k} c0 {-28*k} {32*k} {-28*k} {32*k} 0 Z', col, f=W)


def enveloppe_(x, y, k=1, col=B):
    return P(f'M{x-28*k} {y-18*k} h{56*k} v{36*k} h{-56*k} Z M{x-28*k} {y-18*k} l{28*k} {22*k} l{28*k} {-22*k}', col, f=W)


def loupe_(x, y, k=1, col=R):
    return c(x, y, 14*k, col, 3, W) + P(f'M{x+10*k} {y+10*k} l{14*k} {14*k}', col, 4.4)


def dossier_(x, y, w=44, h=32, col=B):
    return P(f'M{x} {y} h{w*.36:.0f} l5 6 h{w*.64-5:.0f} v{h-6} h{-w} Z', col, f=W)


def clef(x, y, k=1, col=R):
    return c(x, y, 9*k, col, 2.8, W) + P(f'M{x+9*k} {y} h{30*k} v{8*k} M{x+30*k} {y} v{7*k}', col, 3)


def cloche_(x, y, k=1, col=R):
    return P(f'M{x-16*k} {y+10*k} c{7*k} {-6*k} {2*k} {-28*k} {16*k} {-28*k} c{14*k} 0 {9*k} {22*k} {16*k} {28*k} Z M{x-5*k} {y+12*k} a{5*k} {5*k} 0 0 0 {10*k} 0', col, f=W)


def place(x, y, a, h, k=1):
    """Pose un morceau de dessin à (x, y), tourné de a degrés."""
    return f'<g transform="translate({x} {y}) rotate({a}) scale({k})">{h}</g>'


def caisse():
    """La caisse à outils ouverte : tournevis, marteau, clé plate, et un câble réseau qui pend au bord."""
    tournevis = (P('M-1.3 0 V-20 H1.3 V0', B, 1.7, W) + P('M-4.5 -36 C-4.5 -41 4.5 -41 4.5 -36 V-25 C4.5 -22 2.5 -22 2.5 -19 H-2.5 C-2.5 -22 -4.5 -22 -4.5 -25 Z', R, 1.7, W)
                 + P('M-1.5 -36 V-26 M1.7 -36 V-26', R, 1.2))
    marteau = (P('M-2.4 0 L-2 -30 H2 L2.4 0', B, 1.7, W)
               + P('M-12 -38 H-6 V-36.5 H4 C10 -36.5 13 -33 14 -27 C11 -30 8 -30 4 -29.5 H-6 V-28 H-12 Z', R, 1.7, W))
    plate = P('M-2.6 0 V-21 C-9 -24 -9 -33 -4 -37 V-29.5 L0 -27.5 L4 -29.5 V-37 C9 -33 9 -24 2.6 -21 V0', B, 1.7, W)
    # la prise RJ45 en volume : manchon, dessus, côté, bout, contacts, languette
    prise = (P('M-5 1.5 L-3.5 -1 H1 V5.5 H-5 Z', V_, 1.6, W) + P('M0 0 L4 -5 H18 L14 0 Z', B, 1.7, W) + P('M0 0 H14 V8 H0 Z', B, 1.7, W)
             + P('M14 0 L18 -5 V3 L14 8 Z', B, 1.7, W) + P('M11 -.8 L14.6 -4.4 M8.6 -.8 L12.2 -4.4 M14 2.5 L18 -2.5', R, 1.2) + P('M2 8 L4 11 H10 L11 8', B, 1.4, W))
    return place(1, -2, 0, (
        P('M18 34 L24 10 H88 L82 34 Z', B, 1.7, W) + P('M46 10 C46 3 64 3 64 10', B, 2) + P('M4 44 L18 34 H82 L68 44 Z', B, 1.7, W)
        + place(24, 46, -10, tournevis, .86) + place(41, 46, 3, marteau, .86) + place(58, 46, 12, plate, .86)
        + P('M4 44 H68 V76 H4 Z', B, 1.7, W) + P('M68 44 L82 34 V66 L68 76 Z', B, 1.7, W) + P('M4 52 H68 L82 42', B, 1.3) + P('M31 48 h10 v9 h-10 Z', R, 1.7, W)
        + P('M66 42 C68 34 76 33 78 40', V_, 2.8) + place(79, 45, 68, prise, .85)), 1.06)


t = lambda x, y, s, col=B, z=18, a='middle', w=700: T(x, y, s, col, z, w, a)

I = {
    # le TP lui-même
    'enonce': page_() + lignes(35, 28, 4) + P('M66 66 L88 36 l6 5 L72 71 l-8 3 Z M84 41 l6 5', R, 2.4, W),
    'choix': P('M50 12 v52 M34 68 h32 M20 24 Q50 14 80 24 M20 24 l-11 24 h22 Z M80 24 l-11 24 h22 Z', f=W) + coche(20, 14, .6) + c(50, 12, 3, B, 2.6, W),
    'schema': nuage(50, 17, .33) + P('M50 26 V40 M44 58 L26 66 M56 58 L74 66') + routeur(50, 49, .42) + switch(22, 70, .3) + switch(76, 70, .3),
    'terminal': ecran() + t(27, 36, '&gt;_', R, 24) + P('M44 32 h30 M22 46 h40', B, 2),
    'engrenage': P('M42 10 h12 l2 9 l8 4 l9 -4 l7 10 l-6 7 v9 l6 7 l-7 10 l-9 -4 l-8 4 l-2 9 h-12 l-2 -9 l-8 -4 l-9 4 l-7 -10 l6 -7 v-9 l-6 -7 l7 -10 l9 4 l8 -4 Z', f=W) + c(48, 40.5, 11, B, 2.6, W),
    'tests': page_() + ''.join(coche(38, y, .55) for y in (28, 42, 56)) + P('M48 28 h18 M48 42 h18 M48 56 h14', B, 2),
    'chrono': c(50, 45, 25, B, 2.8, W) + P('M45 12 h10 M50 12 v8 M69 22 l6 -6') + P('M50 45 L50 28 M50 45 L62 52', R, 3) + P('M50 24 v3 M50 63 v3 M29 45 h3 M68 45 h3', B, 2),
    'deux-heures': c(50, 45, 25, B, 2.8, W) + P('M50 24 v3 M50 63 v3 M29 45 h3 M68 45 h3', B, 2) + P('M50 45 V27 M50 45 L60 39', R, 3),
    'minuit': c(50, 45, 25, B, 2.8, W) + P('M50 24 v3 M50 63 v3 M29 45 h3 M68 45 h3', B, 2) + P('M50 45 V27', R, 3) + P('M50 45 V33', R, 5),
    'ethernet': P('M22 16 h56 v48 h-56 Z', f=W) + P('M32 54 v-20 h8 v-8 h20 v8 h8 v20 Z') + P('M40 54 v-9 M47 54 v-9 M54 54 v-9 M61 54 v-9', R, 2.4),
    'panne': P('M4 46 C16 34 26 52 37 40 M63 42 C74 30 84 52 96 38', B, 3.4) + P('M37 40 l6 -5 M37 40 l7 2 M63 42 l-7 -4 M63 42 l-6 4', B, 2) + P('M50 10 l-4 11 M36 14 l5 9 M64 14 l-6 9 M50 58 v10', R, 3),
    'noeud': P('M6 58 C30 60 60 52 62 34 C63 18 40 16 40 32 C40 50 66 56 94 26', B, 3.4) + t(74, 24, '?', R, 32),
    'idee': P('M38 48 C22 34 32 10 50 10 C68 10 78 34 62 48 L60 56 H40 Z', f=W) + P('M41 62 h18 M44 68 h12') + P('M44 34 l6 6 l6 -6 M50 40 v14', R, 2.4) + P('M18 20 l6 4 M82 20 l-6 4 M12 40 h7 M88 40 h-7', R, 2.4),
    'bilan': page_(18, 8, 50, 64) + lignes(27, 26, 4, 30) + c(70, 56, 15, R, 2.8, W) + coche(68, 56, .8),
    'suite': P('M10 62 C24 40 40 70 52 46 C58 34 66 30 80 28', B, 3) + P('M70 18 L84 27 L74 40', R, 3.2) + P('M10 62 l-3 -6 M10 62 l6 -3', B, 2),
    'limite': P('M50 10 L86 68 H14 Z', R, 3, W) + P('M50 30 v19', R, 4) + c(50, 58, 1.8, R, 3),
    # le réseau
    'routeur': routeur(50, 42, .8),
    'deux-routeurs': nuage(50, 15, .36) + P('M40 25 L28 40 M60 25 L74 40') + routeur(25, 52, .45, V_) + routeur(76, 52, .45) + coche(25, 72, .5),
    'partage': routeur(26, 20, .42) + routeur(76, 20, .42) + P('M26 32 V52', V_, 3) + P('M76 32 V52', R, 3) + pc(26, 62, .42) + pc(76, 62, .42),
    'switch': switch(46, 42, .68),
    'boucle': switch(50, 16, .4) + switch(20, 64, .34) + switch(78, 64, .34) + P('M42 26 L24 54 M58 26 L76 54') + P('M42 66 H56', B).replace('<path', '<path class="tirets"') + croix(49, 52, .6),
    'vlan': switch(48, 18, .56) + P('M24 32 C22 50 18 52 16 66', B, 3.2) + P('M46 32 C46 46 48 52 46 66', R, 3.2) + P('M66 32 C68 48 76 52 78 66', V_, 3.2) + t(17, 78, '10', B, 13) + t(47, 78, '20', R, 13) + t(79, 78, '30', V_, 13),
    'inonde': switch(50, 58, .62) + ''.join(P(f'M{x} {y} v13 m-4 -5 l4 5 l4 -5', R, 2.4) for x, y in ((22, 14), (34, 24), (46, 12), (58, 22), (70, 13), (82, 24))),
    'requete': pc(20, 40, .38) + tour(82, 40, .48) + fl(40, 34, 64, 34, B, 2.6, 7) + fl(64, 48, 40, 48, R, 2.6, 7),
    'mur': mur(50, 42, .84),
    'filtre': mur(52, 40, .52) + croix(12, 28, .8) + P('M2 54 H24', V_, 3) + fl(80, 54, 98, 54, V_, 3),
    'dmz': P('M8 12 H92 V70 H8 Z', R, 2.4, W).replace('<path', '<path class="tirets"') + tour(34, 44, .5) + tour(66, 44, .5) + t(50, 9, '', R, 14),
    'panneau': P('M48 12 V74', B, 3.4) + P('M48 16 H80 l9 8 l-9 8 H48 Z', f=W) + P('M48 38 H20 l-9 8 l9 8 H48 Z', R, f=W) + P('M40 75 h18', B, 2),
    'cable': P('M4 62 C26 72 34 40 50 40', B, 5) + P('M50 26 h28 v28 h-28 Z M78 32 h14 v16 h-14', f=W) + P('M56 26 v9 M62 26 v9 M68 26 v9 M74 26 v9', B, 2),
    'wifi': P('M18 34 C36 14 64 14 82 34 M29 46 C41 33 59 33 71 46 M40 57 C46 51 54 51 60 57', B, 3.4) + c(50, 67, 3, R, 3.4),
    'nat': P('M14 18 h26 v44 h-26 Z', f=W) + P('M60 18 h28 v44 h-28 Z', f=W) + fl(42, 34, 58, 34, R, 2.6, 6) + fl(58, 48, 42, 48, V_, 2.6, 6) + lignes(19, 30, 3, 16) + lignes(66, 30, 3, 16),
    'baie': P('M26 6 h48 v68 h-48 Z', f=W) + P('M30 14 h40 v9 h-40 Z M30 27 h40 v9 h-40 Z M30 40 h40 v9 h-40 Z') + P('M36 18 v1 M42 18 v1 M36 31 v1 M42 31 v1', R, 3) + P('M64 18 C82 24 84 40 64 45', V_, 2.4),
    # les serveurs
    'serveur': tour(48, 44, .78),
    'nas': nas(50, 42, .82),
    'raid': P('M12 20 h32 v44 h-32 Z M56 20 h32 v44 h-32 Z', f=W) + c(28, 40, 11) + c(72, 40, 11) + c(28, 40, 2) + c(72, 40, 2) + fl(38, 12, 62, 12, R, 2.6, 7) + fl(62, 12, 38, 12, R, 2.6, 7),
    'domaine': P('M50 26 V40 M50 40 H20 V48 M50 40 H80 V48 M50 40 V48') + tour(50, 16, .32) + bonhomme(20, 60, .55) + bonhomme(50, 60, .55, R) + bonhomme(80, 60, .55),
    'compte': bonhomme(34, 44, 1.2) + clef(56, 56, .8),
    'gpo': page_(8, 8, 40, 54) + lignes(16, 26, 3, 22) + pc(74, 34, .46) + fl(50, 40, 60, 40, R, 2.6, 6) + P('M50 56 C58 62 66 60 72 54', R, 2.4),
    'badge': P('M50 4 L40 18 M50 4 L60 18', R) + P('M26 18 h48 v54 h-48 Z M44 24 h12', f=W) + bonhomme(50, 48, .7) + P('M36 66 h28', B, 2),
    'vm': P('M12 10 h76 v60 h-76 Z', f=W) + P('M20 24 h28 v18 h-28 Z M54 24 h26 v18 h-26 Z M20 48 h28 v16 h-28 Z M54 48 h26 v16 h-26 Z', B, 2.2) + P('M18 17 h1 M24 17 h1', R, 3.4) + t(34, 39, 'VM', R, 13),
    'azure': nuage(50, 30, .42) + P('M50 42 V56', R, 2.8) + tour(50, 29, .24) + P('M34 58 h32 v14 h-32 Z', f=W) + P('M40 65 h14', B, 2),
    'cloud': nuage(50, 42, .44) + P('M42 50 V38 l-6 6 M42 38 l6 6 M60 36 V50 l-6 -6 M60 50 l6 -6', R, 2.6),
    'inventaire': page_(10, 8, 46, 62) + P('M18 28 h5 v5 h-5 Z M18 41 h5 v5 h-5 Z M18 54 h5 v5 h-5 Z', B, 2) + P('M29 31 h18 M29 44 h18 M29 57 h12', B, 2) + pc(78, 46, .4) + fl(66, 40, 54, 36, R, 2.4, 6),
    'site': P('M10 12 h80 v56 h-80 Z M10 25 h80', f=W) + P('M17 19 h1 M23 19 h1 M29 19 h1', R, 3.4) + P('M18 34 h30 M18 43 h30 M18 52 h20', B, 2) + P('M58 34 h24 v24 h-24 Z M58 52 l9 -9 l7 6 l8 -7', B, 2),
    'https': P('M10 12 h80 v56 h-80 Z M10 27 h80', f=W) + P('M32 19.5 h48', B, 2) + cadenas_(20, 19, .32, V_) + cadenas_(50, 46, .95, V_),
    'base': P('M22 18 v44 c0 14 56 14 56 0 v-44', f=W) + '<ellipse cx="50" cy="18" rx="28" ry="9" stroke="#1d3fa8" stroke-width="2.6" fill="#fff"/>' + P('M22 33 c0 13 56 13 56 0 M22 47 c0 13 56 13 56 0'),
    'transfert': dossier_(4, 30, 36, 28) + dossier_(60, 30, 36, 28) + P('M24 22 C36 8 62 8 74 21', R, 2.8) + fl(68, 14, 75, 22, R, 2.8, 8),
    'dossier': dossier_(16, 18, 66, 48) + P('M16 32 h66', B, 2),
    'droits': dossier_(10, 20, 58, 44) + cadenas_(74, 52, .85, R),
    'lecteurs': dossier_(6, 12, 34, 25) + dossier_(6, 46, 34, 25) + pc(76, 40, .5) + P('M42 26 L56 34 M42 58 L56 48', R, 2.4) + t(76, 42, 'P:', R, 15),
    'script': page_(22, 6, 54, 68) + t(38, 33, '#!', R, 17) + P('M32 44 h30 M38 53 h26 M32 62 h18', B, 2),
    'planifie': P('M14 16 h54 v52 h-54 Z M14 30 h54 M28 10 v12 M54 10 v12', f=W) + P('M22 40 h5 M34 40 h5 M46 40 h5 M22 52 h5 M34 52 h5', B, 3) + c(76, 54, 15, R, 2.6, W) + P('M76 54 V45 M76 54 l6 4', R, 2.4),
    'sauvegarde': P('M22 12 h46 l10 10 v46 h-56 Z', f=W) + P('M34 12 v18 h28 v-18 M32 68 v-24 h36 v24 M39 52 h22 M39 60 h22', B, 2.2) + P('M54 16 v9', R, 3),
    'restaure': P('M28 24 A28 28 0 1 1 22 46', B, 3.2) + P('M26 10 V26 H42', B, 3.2) + P('M50 26 V44 l12 8', R, 3),
    'arret': P('M36 20 A28 28 0 1 0 64 20', B, 3.6) + P('M50 10 V42', R, 4),
    'composants': P('M28 18 h44 v44 h-44 Z', f=W) + P('M38 28 h24 v24 h-24 Z', B, 2.2) + P(''.join(f'M{x} 18 v-9 M{x} 62 v9 M28 {x-10} h-9 M72 {x-10} h9 ' for x in (38, 50, 62)), B, 2.2) + P('M44 40 h12', R, 2.6),
    'barrette': P('M8 28 h84 v26 h-38 v-4 h-6 v4 h-40 Z', f=W) + P(''.join(f'M{x} 34 h11 v12 h-11 Z ' for x in (14, 31, 58, 75)), B, 2.2) + P(''.join(f'M{x} 54 v5 ' for x in range(13, 92, 7) if not 46 < x < 55), R, 2),
    'graphe': P('M14 10 V68 H92', B, 3) + P('M18 58 L32 44 L44 50 L58 24 L70 34 L88 14', R, 3.2),
    'surveille': ecran() + P('M18 38 H32 L38 24 L46 48 L53 30 L58 38 H82', R, 3) + '',
    'alerte': pc(34, 46, .62) + P('M22 40 h12 l4 -8 l5 14 l4 -6', B, 2) + cloche_(76, 26, .9),
    'telephone': P('M34 6 h32 v68 h-32 Z M34 15 h32 M34 62 h32 M47 68 h6', f=W) + P('M41 30 h18 M41 40 h18 M41 50 h10', R, 2.2),
    'conteneurs': ''.join(P(f'M{x} {y} h24 v16 h-24 Z M{x+8} {y} v16 M{x+16} {y} v16', B, 2.2, W) for x, y in ((12, 28), (38, 28), (38, 10), (64, 28))) + P('M4 48 H96 C92 66 76 70 60 70 H34 C18 70 8 62 4 48 Z', R, 2.8, W),
    'carte': P('M8 20 h80 v38 h-80 Z M8 14 v54 M20 58 v7 h40 v-7', f=W) + c(34, 39, 13) + c(68, 39, 13) + P('M34 30 v18 M25 39 h18 M68 30 v18 M59 39 h18', R, 2.2),
    # la sécurité
    'cadenas': cadenas_(50, 40, 1.45),
    'cle': clef(22, 42, 1.45),
    'certificat': P('M12 12 h70 v46 h-70 Z', f=W) + lignes(22, 24, 3, 46) + c(70, 54, 10, R, 2.8, W) + P('M64 62 l-3 13 l9 -5 l9 5 l-3 -13', R, 2.6, W),
    'attaque': P('M32 60 C18 50 18 14 50 12 C82 14 82 50 68 60 V70 H32 Z', f=W) + c(38, 40, 7, R, 3) + c(62, 40, 7, R, 3) + P('M50 48 l-4 7 h8 Z M42 62 v8 M50 62 v8 M58 62 v8', B, 2.2),
    'bouclier': P('M50 8 L80 18 V38 C80 56 66 68 50 74 C34 68 20 56 20 38 V18 Z', f=W) + coche(48, 40, 1.4),
    'loupe': page_(14, 8, 48, 64) + lignes(23, 28, 4) + loupe_(62, 46, 1),
    'score': P('M12 62 A38 38 0 0 1 88 62', B, 3.4) + P('M12 62 h8 M88 62 h-8 M24 35 l5 5 M76 35 l-5 5 M50 24 v7', B, 2.4) + P('M50 62 L27 44', V_, 3.4) + c(50, 62, 4, V_, 3, W),
    'plan': page_(20, 6, 58, 68) + t(30, 28, '1', R, 15) + t(30, 45, '2', R, 15) + t(30, 62, '3', R, 15) + P('M40 23 h28 M40 40 h28 M40 57 h20', B, 2),
    'proxy': pc(16, 42, .32) + mur(50, 42, .3) + c(86, 40, 9, B, 2.6, W) + P('M30 40 h4 M66 40 h9', B, 3) + P('M38 14 h24 l-9 11 v7 l-6 -4 v-3 Z', R, 2.4, W),
    'donnees': bonhomme(28, 44, .95) + P('M50 26 h38 M50 40 h38 M50 54 h24', B, 2) + P('M52 26 h30', R, 7) + P('M52 40 h20', R, 7),
    'interdit': c(50, 40, 28, R, 3.4, W) + P('M31 20 L69 60', R, 3.4) + P('M34 46 h32', B, 2),
    # le code et le reste
    'calcul': P('M26 6 h48 v68 h-48 Z M33 13 h34 v13 h-34 Z', f=W) + P(''.join(f'M{x} {y} h6 v5 h-6 Z ' for x in (34, 47, 60) for y in (35, 47, 59)), B, 2.2) + t(58, 24, '/26', R, 12),
    'medicament': P('M12 52 L46 18 C60 6 76 22 64 36 L30 70 C16 80 2 66 12 52 Z', f=W) + P('M29 35 L47 53', R, 3) + P('M72 56 a13 13 0 1 0 .1 0 M62 62 l20 14', B, 2.6),
    'code': t(50, 52, '&lt; / &gt;', B, 36) + P('M20 66 C40 60 60 72 80 64', R, 2.6),
    'casque': P('M20 46 C18 6 82 6 80 46', B, 3.4) + P('M14 42 h12 v22 h-12 Z M74 42 h12 v22 h-12 Z', f=W) + P('M80 64 C78 74 66 74 56 72', B, 2.6) + c(53, 72, 3, R, 3),
    'postes': P('M4 8 h66 v46 h-66 Z M31 54 l-3 12 M43 54 l3 12 M18 67 h38', f=W) + P('M25 18 h11 v11 h-11 Z M39 18 h11 v11 h-11 Z M25 32 h11 v11 h-11 Z M39 32 h11 v11 h-11 Z', R, 2.4, W)
              + P('M66 28 h26 v46 h-26 Z M75 34 h8', B, 2.6, W) + coche(77, 54, .7),
    'stage': P('M12 26 h76 v44 h-76 Z M38 26 v-10 h24 v10 M12 44 h76', f=W) + P('M45 40 h10 v9 h-10 Z', R, 2.6, W),
    'boutique': P('M16 34 V70 H84 V34 M42 70 V48 H58 V70', f=W) + P('M12 14 H88 L92 32 H8 Z', B, 2.6, W) + P('M8 32 c5 9 16 9 21 0 c5 9 16 9 21 0 c5 9 16 9 21 0 c5 9 16 9 21 0', R, 2.6, W),
    'courrier': enveloppe_(50, 42, 1.25),
    'courrier-sur': enveloppe_(42, 38, 1.1) + cadenas_(78, 54, .8, R),
    'courrier-non': enveloppe_(46, 42, 1.2) + croix(82, 22, 1.1),
    'norme': page_(16, 6, 54, 68) + t(41, 35, 'RFC', R, 17) + lignes(25, 47, 3, 34) + coche(82, 58, 1),
    'france': enveloppe_(28, 24, .72, V_) + enveloppe_(74, 24, .56) + enveloppe_(20, 60, .56) + enveloppe_(52, 60, .56) + enveloppe_(84, 60, .5),
    'camera': P('M20 20 h50 v26 h-50 Z M70 27 l14 -6 v24 l-14 -6', f=W) + c(34, 33, 7) + P('M44 46 V62 M30 66 h28', B, 2.8) + P('M10 14 l5 5 M8 32 h6', R, 2.4),
    'rancon': dossier_(8, 14, 60, 46) + P('M18 32 v18 M28 32 v18 M38 32 v18 M48 32 v18 M58 32 v18', R, 2.6) + P('M94 50 C84 42 74 48 74 60 C74 72 84 78 94 70 M68 57 h18 M68 64 h16', R, 3.2),
    'aveugle': P('M10 40 C28 14 72 14 90 40 C72 64 28 64 10 40 Z', f=W) + c(50, 40, 11) + P('M22 68 L78 12', R, 3.6),
    'diplome': P('M8 30 L50 14 L92 30 L50 46 Z', f=W) + P('M26 38 v18 c12 10 36 10 48 0 v-18') + P('M84 33 v26 l-4 9 h9 l-4 -9', R, 2.6),
    'ecole': P('M50 16 C40 10 24 10 12 14 V64 C24 60 40 60 50 66 C60 60 76 60 88 64 V14 C76 10 60 10 50 16 Z M50 16 V66', f=W) + lignes(20, 28, 3, 22) + lignes(58, 28, 3, 22),
    'equerre': P('M14 68 H84 L14 12 Z M26 58 H56 L26 34 Z', f=W) + P('M66 14 l18 18 M66 32 l18 -18', R, 3),
    'personne': bonhomme(50, 46, 1.55),
    # les rubriques de l'accueil : l'étiquette du cahier, les outils, un mot laissé sur une feuille
    'etiquette': P('M8 10 h84 v60 h-84 Z', R, 2.8, W) + P('M13 15 h74 v50 h-74 Z', B, 1.8) + t(50, 33, 'Maxime F.', B, 17) + P('M20 40 h60 M20 56 h60', B, 1.6) + t(50, 53, 'BTS SIO', R, 14),
    'outils': caisse(),
    'mot': P('M22 8 h56 v52 l-12 12 h-44 Z M78 60 h-12 v12', f=W) + P('M30 4 v9 M40 4 v9 M50 4 v9 M60 4 v9 M70 4 v9', B, 2.2) + t(50, 33, 'Écrivez-', R, 14) + t(50, 48, 'moi !', R, 14) + P('M29 58 h24', B, 2),
    'bulle': P('M12 12 H88 V54 H46 L30 72 V54 H12 Z', f=W) + P('M24 26 H76 M24 38 H60', R, 2.4),
    'depart': P('M12 68 H88', B, 2.6) + P('M30 68 V12', B, 3.2) + P('M30 14 C44 6 54 22 74 14 V40 C54 48 44 32 30 40', R, 2.8, W),
    'crayon': P('M18 62 L26 44 L70 8 L82 22 L38 58 Z M26 44 L38 58 M62 15 L74 29', f=W) + P('M18 62 l7 -3 l-3 -5 Z', R, 2.4) + P('M40 72 C52 66 64 78 86 68', R, 2.4),
}


def petit(nom, cls=''):
    """Un petit dessin, décoratif : le texte à côté dit déjà tout."""
    h = I[nom].replace('font-size', 'font-family="Ecriture, cursive" font-size')
    h = re.sub(r'(\d+\.\d\d)\d+', r'\1', h)
    return f'<svg class="petit-dessin{" " + cls if cls else ""}" viewBox="-2 -2 104 84" aria-hidden="true" focusable="false"><g filter="url(#tremble)">{h}</g></svg>'


FILTRE = ('<svg class="reserve" aria-hidden="true" focusable="false"><filter id="tremble" x="-5%" y="-5%" width="110%" height="110%">'
          '<feTurbulence baseFrequency=".035" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="3"/></filter></svg>')

if __name__ == '__main__':  # planche de contrôle : python3 petits.py fichier.html
    import sys
    cases = ''.join(f'<div>{petit(n)}<p>{n}</p></div>' for n in I)
    open(sys.argv[1], 'w').write(f'<!DOCTYPE html><meta charset="utf-8"><style>@font-face{{font-family:Ecriture;src:url(../feuille/polices/ecriture-gras.woff2)}}body{{display:grid;grid-template-columns:repeat(11,1fr);gap:8px;font:13px sans-serif;margin:8px}}p{{margin:0;text-align:center}}path,circle,ellipse{{stroke-linecap:round;stroke-linejoin:round}}.reserve{{position:absolute;width:0;height:0}}</style>{FILTRE}{cases}')
