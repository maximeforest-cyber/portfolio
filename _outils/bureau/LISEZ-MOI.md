# Le bureau de l'animation d'entrée

Dans un dossier de travail (variable `BUREAU`), hors du dépôt :

1. `dl.py` télécharge les textures (Poly Haven, CC0) et `tex.py` dessine la couverture, l'écran, le post-it, dans `tex/`. Avant, convertir en `.ttf` dans `tex/` les polices de `feuille/polices/` (`ecriture`, `ecriture-gras`, `lecture-800`) avec `fontTools` : `f = TTFont('x.woff2'); f.flavor = None; f.save('tex/x.ttf')`.
2. `rendre.sh mode largeur échantillons` calcule avec Blender (Windows) : `prof_large 800 1`, `large 2800 64`, `pres_large 5800 64`, `pres_ouvert_large 5800 64`, `prof_port 300 1`, `port 1100 64`, `pres_port 1750 64`, `pres_ouvert_port 1750 64`.
3. Depuis ce dossier de travail, `relief.py` et `finir.py` écrivent les images dans `feuille/entree/`.

Si la caméra change, reporter les valeurs de `cam_*.json` dans `BUREAU` (`feuille/entree.js`) ; `cadre` y est compté depuis le haut.
