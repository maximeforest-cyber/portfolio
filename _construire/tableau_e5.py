"""Remplit le tableau de synthèse officiel de l'épreuve E5 depuis competences.py.

    python3 _construire/tableau_e5.py sortie.xlsx

Le modèle est celui de la session 2026 (annexe VI-1), inchangé : _construire/tableau-e5-modele-2026.xlsx.
Pour la session 2027, remplacer le modèle s'il change. Rien de tout cela n'est publié sur le site.
"""
import re, sys, zipfile
from html import escape
from pathlib import Path
from competences import FORMATION, ANNEE_1, ANNEE_2, INTITULES

ICI = Path(__file__).parent
URL = 'https://forestmaxime-pf.fr/'
ENTETE = {'A3': 'NOM et prénom : FOREST Maxime', 'A4': 'Centre de formation : Lycée Saint-Adjutor, Vernon',
          'G4': '☒ SISR', 'A5': f'Adresse URL du portfolio : {URL}'}
DOCS = {'Stage': f'Rapport de stage : {URL[8:]}rapport-de-stage-maxime-forest.pdf', 'Veille': f'Fiches et attestations : {URL[8:]}#veille'}

for page, nom, _, comp in FORMATION + ANNEE_1 + ANNEE_2:
    assert set(comp) <= set(INTITULES), f'compétence inconnue : {nom}'
    assert not page or (ICI / f'textes/projets/{page}.html').exists(), f'page inconnue : {page}'

src = zipfile.ZipFile(ICI / 'tableau-e5-modele-2026.xlsx')
x = src.read('xl/worksheets/sheet1.xml').decode()
avant, corps, apres = re.match(r'(.*<sheetData>)(.*)(</sheetData>.*)', x, re.S).groups()
lignes = {int(n): r for r, n in re.findall(r'(<row r="(\d+)"[^>]*?(?:/>|>.*?</row>))', corps, re.S)}


def deplace(ligne, n):
    ligne = re.sub(r'<row r="\d+"', f'<row r="{n}"', ligne)
    return re.sub(r'<c r="([A-Z]+)\d+"', rf'<c r="\g<1>{n}"', ligne)


def ecrit(ligne, case, texte, style=None):
    neuf, combien = re.subn(rf'<c r="{case}"((?: s="\d+")?)[^>]*?(?:/>|>.*?</c>)',
                            lambda m: f'<c r="{case}"{style or m[1]} t="inlineStr"><is><t xml:space="preserve">{escape(texte)}</t></is></c>', ligne, flags=re.S)
    assert combien == 1, case
    return neuf


# Un bloc : la ligne vide du modèle, recopiée autant de fois qu'il faut (deux lignes au moins pour un stage).
sortie, n, titres = [lignes[i] for i in range(1, 9)], 9, []
for case, texte in ENTETE.items():
    i = int(case[1:]) - 1
    sortie[i] = ecrit(sortie[i], case, texte)
for titre, modele, places, liste in ((None, 10, 0, FORMATION), (19, 21, 2, ANNEE_1), (27, 29, 2, ANNEE_2)):
    if titre:
        sortie.append(deplace(lignes[titre], n)); titres.append(n); n += 1
    for k in range(max(places, len(liste))):
        r = deplace(lignes[34 if titre == 27 and k == places - 1 else modele], n)
        if k < len(liste):
            page, nom, periode, comp = liste[k]
            doc = f'Compte rendu : {URL[8:]}projets/{page}.html' if page else DOCS[nom.split()[0]]
            r = re.sub(r' ht="[\d.]+"', ' ht="49"', r)     # la place de trois lignes
            r = ecrit(r, f'A{n}', f'{nom}\n{doc}')
            r = ecrit(r, f'B{n}', periode, ' s="12"')       # le style de la colonne A : il passe à la ligne
            for col, c in zip('CDEFGH', INTITULES):
                if c in comp:
                    r = ecrit(r, f'{col}{n}', 'X')
        sortie.append(r); n += 1
apres = apres.replace('A19:H19', f'A{titres[0]}:H{titres[0]}').replace('A27:H27', f'A{titres[1]}:H{titres[1]}')
x = re.sub(r'<dimension ref="[^"]*"', f'<dimension ref="A1:AQ{n}"', avant) + ''.join(sortie) + apres
classeur = src.read('xl/workbook.xml').decode()
assert '$A$1:$H$35<' in classeur
change = {'xl/worksheets/sheet1.xml': x, 'xl/workbook.xml': classeur.replace('$A$1:$H$35<', f'$A$1:$H${max(n, 35)}<'),
          # sans les noms des auteurs du modèle
          'docProps/core.xml': re.sub(r'(<(dc:creator|cp:lastModifiedBy)>)[^<]*', r'\1', src.read('docProps/core.xml').decode())}
with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as z:
    for i in src.infolist():
        z.writestr(i.filename, change.get(i.filename) or src.read(i.filename))
print(sys.argv[1], f'{len(FORMATION) + len(ANNEE_1) + len(ANNEE_2)} réalisations. Modèle de la session 2026 : vérifier celui de ta session avant de le rendre.')
