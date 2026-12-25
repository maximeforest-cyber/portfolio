# Portfolio forestmaxime-pf.fr : consignes pour Claude

Mon portfolio de BTS SIO option SISR. On se tutoie, en français simple. Tout le contenu du site est en français.

## 1. Comment le site est fait et hébergé

- Site statique, sans framework ni ressource externe. (23/12/2026) Présentation « feuille de TP » : **les pages en ligne sont construites**. On écrit les textes dans `_construire/textes/` (jamais publié), puis on lance `python3 _construire/construire.py` depuis la racine, et on commite les deux. Ne jamais modifier à la main `index.html`, `404.html` ni `projets/*.html` : la construction suivante effacerait le changement. (Python avec `fontTools` ; rien ne se construit chez GitHub.)
- Hébergé sur **GitHub Pages** depuis la branche `main` du dépôt public `maximeforest-cyber/portfolio` (remote SSH `git@github.com:maximeforest-cyber/portfolio.git`). Domaine `forestmaxime-pf.fr` (fichier `CNAME`, ne pas y toucher). Un `git push` sur `main` met le site en ligne en une à deux minutes.
- `_config.yml` sert uniquement à exclure de la publication les fichiers de travail (consignes, `_construire/`, `_outils/`, essais) : tout nouveau fichier de travail en Markdown doit y être ajouté, sinon GitHub Pages le publie en page web.
- Fichiers :
  - `_construire/textes/index.html` : le texte de l'accueil, avec ses rubriques (`#a-propos` avec le CV intégré, `#competences`, `#projets`, `#parcours`, `#certifications`, `#veille`, `#contact`) ;
  - `_construire/textes/projets/*.html` : un compte rendu par projet, tous bâtis sur le même modèle (parties `<div class="part" id="partie-N">` avec titre `<h2><span class="n">0N</span>…</h2>`, captures en `<figure class="shot">`, navigation `pager` Précédent / Suivant en bas). Ces textes gardent les classes de l'ancien site : elles servent au générateur, et ces fichiers ne s'ouvrent plus tels quels ;
  - `_construire/*.py` : `construire.py` (les pages, le schéma de l'accueil), `schemas.py` (le schéma de chaque compte rendu), `petits.py` (les petits dessins), `croquis.py`, `refaits.py` et `figures.py` (schémas, tableaux et graphiques redessinés au stylo) ;
  - `_construire/police.py` : fabrique la police « Ecriture » (`python3 _construire/police.py`, puis reconstruire avec `V` augmenté) : trois tracés par lettre et par chiffre, qui alternent. L'icône, le PDF du CV et les images de partage s'en servent aussi : à refaire à part ;
  - `_construire/competences.py` : les compétences du BTS de chaque projet (une seule liste) ; elle sert à la ligne « Compétences du BTS » des comptes rendus et au tableau de l'épreuve E5, rempli par `python3 _construire/tableau_e5.py sortie.xlsx` (modèle officiel 2026 ; à remplacer si celui de 2027 change). Un nouveau projet = une ligne ici aussi ;
  - `_construire/cv.py` : fait le PDF du CV (`python3 _construire/cv.py cv-maxime-forest.pdf`) depuis le CV intégré de `textes/index.html`, seule source du texte : changer le CV = changer ce bloc, construire, refaire le PDF. La version à envoyer (adresse, téléphone) prend en plus le fichier privé `contact-prive.txt`, hors du dépôt ;
  - `feuille/` : le style, le script, les polices et les traits, publiés. Après chaque modification de `feuille.css`, `feuille.js`, `entree.js` ou des images d'`entree/`, augmenter `V` en haut de `construire.py` et reconstruire. Sinon, Cloudflare sert l'ancienne version pendant 10 minutes au maximum ;
  - `feuille/entree.js` et `feuille/entree/` : l'animation d'entrée (le bureau, le cahier qui s'ouvre), jouée à chaque arrivée sur l'accueil depuis l'extérieur (Google, LinkedIn, adresse tapée) et à chaque actualisation (demandes de Maxime, 24/12/2026), jamais en revenant d'un projet ; `/?bureau` la rejoue aussi. Les images viennent de Blender : sources et recette dans `_outils/bureau/`. L'image `*-ouvert.webp` montre une page de cahier vide, pas l'accueil : rien à refaire quand l'accueil change ;
  - `favicon.png` : l'icône du site, dessinée par `python3 _outils/icone.py` (augmenter `V` aussi) ;
  - `projets/img/` : captures en **WebP**, nommées `<projet>-NN.webp`, avec `width`, `height`, `alt` et `loading="lazy"` sur chaque `<img>` ;
  - `fichiers/` : archives à télécharger ; PDF du CV et du rapport de stage à la racine ; badges `badge-*.png`.
- Un nouveau projet = un texte dans `_construire/textes/projets/` (copié d'un texte existant), une carte `<article class="card project">` dans `#projets` de `_construire/textes/index.html`, les liens `pager` des textes voisins, une ligne dans `VIGNETTES` (`construire.py`) et un schéma dans `SCHEMAS` (`schemas.py`) ; pour qu'il soit sur le dessin de l'accueil, une entrée dans `LIENS` et une `note(…)` dans chacun des deux dessins (ordinateur et téléphone). L'image de partage : après la construction, `python3 _outils/apercu.py <page>` (à relancer aussi pour `accueil` quand le dessin de l'accueil change). Une nouvelle fiche de veille : une ligne dans `VIGNETTES` aussi.
- L'ancien site (avec le simulateur de paquets, retiré le 23/12/2026) est dans l'historique : commit `b14f5f0`.
- Sécurité : chaque page a une CSP stricte en `<meta>` (`default-src 'none'`, scripts, styles et images en `'self'` seulement). Donc pas de `<script>` ni de `style="…"` en ligne, pas de CDN, pas de police ou d'image externe : tout est dans le dépôt. Garder aussi `canonical`, `og:*` et la `description` à jour dans chaque texte : la construction les reprend.
- Pour voir le site en local : `python3 -m http.server` à la racine du dépôt, puis http://localhost:8000.

## 2. Git : toujours pull avant, push après

- **Avant toute modification** : `git pull`. Si le pull échoue (conflit, accès refusé), s'arrêter et me prévenir, ne rien modifier.
- **Après chaque modification** : commit (message en français qui dit ce qui change sur le site, comme dans l'historique). Le `git push` met le site en ligne : il se fait une fois la vérification passée (niveau 3 pour un contenu nouveau, comme une étape du homelab ; voir `~/.claude/CLAUDE.md`), et avec mon accord. Claude Desktop ne travaille plus sur ce dépôt (29/10/2026).
- La clé SSH a une phrase de passe : si GitHub répond `Permission denied (publickey)`, me demander de taper `! ssh-add ~/.ssh/id_ed25519`, puis réessayer.

## 3. Publier depuis le homelab (`~/homelab/portfolio/`)

Les fiches d'étape du homelab sont rédigées dans `~/homelab/portfolio/` (fiches `etape-N-….md`, captures dans `captures/etape-N/`).

- Ne publier sur le site **que les fiches et les captures choisies**. Jamais les fichiers bruts : `.txt`, relevés (`docs/releves/`), sorties de commandes, fichiers de configuration.
- Avant de publier une capture, la regarder et vérifier qu'elle ne montre **aucune adresse IP publique, aucun e-mail, aucune clé (privée, publique ou empreinte complète), aucun jeton, aucun nom de Wi-Fi (SSID)**, ni aucun nom de prospect. Si c'est le cas : la flouter ou la recadrer, ou ne pas la publier, et me le dire. Même vérification sur le texte de la fiche.
- Une fiche publiée devient un texte dans `_construire/textes/projets/` sur le modèle des autres, puis on reconstruit (pas de Markdown en ligne), et les captures sont converties en WebP dans `projets/img/`.
- Ne jamais publier une fiche qui porte encore la mention « BROUILLON » en haut.

### Ajouter une étape du homelab (une fiche validée)

La recette complète est dans la commande `/publier-etape N` (`.claude/skills/publier-etape/SKILL.md`).

## 4. À chaque nouveauté : une entrée dans `A-PUBLIER.md`

À chaque nouveauté mise sur le site (projet, étape du homelab, certification, veille, mise à jour du CV…), ajouter une entrée **en haut** de `A-PUBLIER.md`. Ce fichier sert à préparer mes posts LinkedIn, que je publie avec Claude Desktop. Format :

```markdown
## AAAA-MM-JJ : <titre de la nouveauté>

- Statut : à relire
- Lien : https://forestmaxime-pf.fr/<page>
- Image proposée : <chemin d'une capture déjà publiée, ou « aucune »>

<texte du post LinkedIn proposé, prêt à relire : court, en français simple, à la première personne, sans exagérer ce que j'ai fait>
```

Je relis et je corrige le texte ; c'est moi qui passe le statut à « publié ». Le texte ne contient que ce qui est déjà visible sur le site (mêmes règles qu'au point 3).
