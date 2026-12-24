"""Les images de partage (LinkedIn, og:image), 1200 x 627, au style du site.

    python3 _outils/apercu.py              toutes les pages
    python3 _outils/apercu.py proxy hsrp   seulement celles-là (« accueil » pour l'accueil)

À lancer après construire.py : le titre, les outils et le schéma sont repris des pages construites.
"""
import re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
NAVIGATEUR = sorted(Path.home().glob('.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[-1]
filtre = lambda t: re.search(r'<svg[^>]*>\s*(?:<defs>)?\s*<filter.*?</svg>', t, re.S)[0]
schema = lambda t: re.search(r'<svg(?=[^>]*class="dessin (?:schema|grand)").*?</svg>', t, re.S)[0]


def image(nom):
    t = (RACINE / ('index.html' if nom == 'accueil' else f'projets/{nom}.html')).read_text()
    if nom == 'accueil':
        surtitre, titre, bas = 'BTS SIO option SISR', 'Maxime Forest', "Je cherche une alternance d'administrateur systèmes, réseaux et sécurité, à partir de septembre 2027."
    else:
        surtitre = 'Maxime Forest, BTS SIO option SISR'
        titre = re.sub('<[^>]+>', '', re.search(r'<h1>(.*?)</h1>', t, re.S)[1])
        texte = (RACINE / f'_construire/textes/projets/{nom}.html').read_text()
        bas = ', '.join(re.findall('<li>(.*?)</li>', re.search(r'<ul class="tags">(.*?)</ul>', texte, re.S)[1]))
    # l'accueil montre son grand dessin, avec les noms des projets : il lui faut plus de place
    texte_l, x, l = (350, 466, 720) if nom == 'accueil' else (620, 740, 436)
    taille = 74 if nom == 'accueil' else 62 if len(titre) < 48 else 54
    page = f'''<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><link rel="stylesheet" href="{(RACINE / 'feuille/feuille.css').as_uri()}">
<style>
html, body {{ margin: 0; padding: 0; width: 1200px; height: 627px; overflow: hidden }}
body {{ position: relative; background: linear-gradient(#e2566b, #e2566b) 60px 0 / 3px 100% no-repeat,
  repeating-linear-gradient(#0000 0 31px, #d0d7f3 31px 32px), repeating-linear-gradient(#0000 0 7px, #f1f4fd 7px 8px),
  repeating-linear-gradient(90deg, #0000 0 31px, #e2e7fa 31px 32px), #fff }}
body::before, body::after {{ content: none }}
.g {{ position: absolute; left: 96px; top: 0; width: {texte_l}px; height: 627px; display: flex; flex-direction: column; justify-content: center; gap: 24px }}
.g p {{ margin: 0; font: 500 27px/36px Lecture; color: #20283f }}
.g .s, .g .u {{ font: 600 30px/36px Ecriture; color: #1d3fa8 }}
.g .u {{ color: #b32121 }}
.g h1 {{ margin: 0; font: 700 {taille}px/1.16 Ecriture; color: #1d3fa8; text-wrap: balance }}
.d {{ position: absolute; left: {x}px; top: 22px; width: {l}px; height: 583px; display: flex; align-items: center; justify-content: center }}
.d svg.dessin {{ display: block; position: static; width: 100%; height: 100%; max-width: none; max-height: none; margin: 0 }}
*, *::before, *::after {{ animation: none !important; transition: none !important }}
</style><body>{filtre(t)}<div class="g"><p class="s">{surtitre}</p><h1>{titre}</h1><p>{bas}</p><p class="u">forestmaxime-pf.fr</p></div><div class="d" data-etat="0">{schema(t)}</div></body></html>'''
    with tempfile.TemporaryDirectory() as d:
        f, png = Path(d) / 'p.html', Path(d) / 'p.png'
        f.write_text(page)
        subprocess.run([NAVIGATEUR, '--no-sandbox', '--hide-scrollbars', '--allow-file-access-from-files', '--window-size=1200,627',
                        '--virtual-time-budget=2500', f'--screenshot={png}', f.as_uri()], check=True, stderr=subprocess.DEVNULL, timeout=60)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '3', RACINE / f'projets/img/apercu-{nom}.jpg'], check=True)
    return nom


noms = sys.argv[1:] or ['accueil'] + sorted(p.stem for p in (RACINE / 'projets').glob('*.html'))
with ThreadPoolExecutor(4) as e:
    print(*e.map(image, noms))
