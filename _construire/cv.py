"""Le CV en PDF : une page, au style du site, avec du vrai texte pour les logiciels de tri (ATS).

    python3 _construire/cv.py cv-maxime-forest.pdf            la version publique
    python3 _construire/cv.py sortie.pdf .../contact-prive.txt    la version à envoyer (adresse et téléphone)

Le texte n'est écrit qu'une fois : c'est le bloc <div class="cv"> de textes/index.html.
Le fichier privé reste hors du dépôt (Téléchargements de Windows, dossier CV-a-envoyer) : deux lignes de contact, puis la rubrique qui remplace « Langues » (titre, texte).
"""
import re, shutil, subprocess, sys, tempfile
from html import escape
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
NAVIGATEUR = sorted(Path.home().glob('.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[-1]
L = 19 * 25.4 / 96      # mm : une ligne du cahier, 19 pixels justes ; tout le texte est posé dessus

t = (RACINE / '_construire/textes/index.html').read_text()
cv = re.search(r'<div class="cv">.*?(?=\s*</details>)', t, re.S)[0].replace('h4>', 'h2>')
cv = re.sub(r'<p class="cv-nom">(.*?)</p>', r'<h1>\1</h1>', cv)
cv = cv.replace('src="cv-photo.jpg"', f'src="{(RACINE / "cv-photo.jpg").as_uri()}"').replace(' loading="lazy"', '')
cv = re.sub(r'(?<=<li>)', '<i>-</i> ', cv)
if len(sys.argv) > 2:
    c1, c2, titre, texte = Path(sys.argv[2]).read_text().strip().splitlines()
    debut = cv.index('<p class="cv-contact">')
    fin = cv.rindex('</p>', 0, cv.index('</div>', debut)) + 4
    cv = cv[:debut] + ''.join(f'<p class="cv-contact">{escape(c)}</p>' for c in (c1, c2)) + cv[fin:]
    cv = cv[:cv.index('<h2>Langues')] + f'<h2>{escape(titre)}</h2><p>' + re.sub(r'(\w+ :)', r'<b>\1</b>', escape(texte)) + '</p></div>'
for mot, lien in (('forestmaxime-pf.fr', 'https://forestmaxime-pf.fr/'), ('sitedepoche.fr', 'https://sitedepoche.fr/'),
                  ('linkedin.com/in/maxime-forest-cyber', 'https://www.linkedin.com/in/maxime-forest-cyber/')):
    if f'{mot}</a>' in cv:      # déjà un lien dans la version publique
        continue
    cv = cv.replace(mot, f'<a href="{lien}">{mot}</a>', 1)
cv = re.sub(r'(?<![:\w.])([\w.]+@[\w.]+\w)', r'<a href="mailto:\1">\1</a>', cv, count=1)

traits = ''.join(f'<path d="M0 {i * L / 4:.3f}H210" stroke="{"#d0d7f3" if i % 4 == 0 else "#f1f4fd"}"/>' for i in range(1, int(297 / L * 4) + 1))
traits += ''.join(f'<path d="M{17 + i * L * 2:.3f} 0V297" stroke="#e2e7fa"/>' for i in range(-1, 22) if i)
feuille = f'<svg class="feuille" aria-hidden="true" viewBox="0 0 210 297"><g stroke-width=".18">{traits}</g><path d="M17 0V297" stroke="#e2566b" stroke-width=".5"/></svg>'
polices = (RACINE / 'feuille/polices').as_uri()
faces = ''.join(f'@font-face{{font-family:{n};font-weight:{g};src:url({polices}/{f}.woff2)}}' for n, g, f in
                (('Ecriture', 700, 'ecriture-gras'), ('Lecture', 500, 'lecture-500'), ('Lecture', 800, 'lecture-800')))
page = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>CV de Maxime Forest : alternance d'administrateur systèmes, réseaux et sécurité</title>
<style>{faces}
@page {{ size: A4; margin: 0 }}
* {{ margin: 0; padding: 0; box-sizing: border-box }}
body {{ width: 210mm; height: 297mm; position: relative; overflow: hidden; print-color-adjust: exact; background: #fff;
  font: 500 10.2pt/{L}mm Lecture; color: #20283f; font-variant-ligatures: none; font-feature-settings: "liga" 0, "clig" 0 }}
.feuille {{ position: absolute; inset: 0; width: 210mm; height: 297mm }}
/* Lettres et espaces à leur vraie largeur : arrondies au pixel, les espaces disparaissaient dans certains logiciels de tri. */
html {{ text-rendering: geometricPrecision }}
.cv {{ position: relative; word-spacing: .09em; padding: {L * 1.3:.3f}mm 11mm 0 21mm }}
/* Pas de position: relative ici : le nom serait écrit en dernier dans le PDF. */
.cv-tete {{ height: {L * 6}mm }}
h1, h2 {{ font: 700 14pt/{L}mm Ecriture; color: #1d3fa8 }}
h1 {{ font-size: 27pt; line-height: {L * 2}mm }}
h2 {{ margin-top: {L * .5}mm; font-size: 15pt; padding-top: 0; height: {L * 1.5}mm; line-height: {L * 1.5}mm }}
b {{ font-weight: 800 }}
a {{ color: inherit; text-decoration: none }}
.cv-titre {{ font: 800 13pt/{L}mm Lecture; color: #1d3fa8 }}
.cv-photo {{ position: absolute; right: 11mm; top: {L * 1.3:.3f}mm; width: {L * 5.7}mm; height: {L * 5.7}mm; border: .5mm solid #1d3fa8 }}
/* La date suit l'intitulé, sur la même ligne : à droite, certains logiciels la liraient à part. */
.d {{ margin-left: 1.5mm;  color: #1d3fa8; font-weight: 800 }}
ul {{ list-style: none }}
li {{ padding-left: 4mm; text-indent: -2.2mm }}
li i {{ font-style: normal; color: #1d3fa8; font-weight: 800 }}
sup {{ font-size: 70%; line-height: 0 }}
</style></head><body>{feuille}{cv}</body></html>'''
with tempfile.TemporaryDirectory() as d:
    pdf = Path(d) / 'cv.pdf'
    f = Path(d) / 'cv.html'
    f.write_text(page)
    subprocess.run([NAVIGATEUR, '--no-sandbox', '--no-pdf-header-footer', '--virtual-time-budget=3000', '--allow-file-access-from-files',
                    f'--print-to-pdf={pdf}', f.as_uri()], check=True, stderr=subprocess.DEVNULL, timeout=60)

    # Les deux défauts déjà vus : une 2e page, et un texte mal lu par les logiciels de tri (mots collés, nom à la fin).
    texte = lambda *o: subprocess.run(['pdftotext', *o, pdf, '-'], check=True, capture_output=True, text=True).stdout
    brut, mots = texte('-raw'), len(texte().split())
    if brut.count('\f') != 1:
        sys.exit(f"{sys.argv[1]} : {brut.count(chr(12))} pages au lieu d'une, raccourcir le CV")
    if not brut.startswith('Maxime Forest') or abs(len(brut.split()) - mots) > 3:
        sys.exit(f'{sys.argv[1]} : texte mal lu ({len(brut.split())} mots au lieu de {mots}), commence par {brut[:30]!r}')
    shutil.copyfile(pdf, sys.argv[1])      # seulement si le contrôle est bon
    print(sys.argv[1], ': une page,', mots, 'mots')
