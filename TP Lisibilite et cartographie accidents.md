Lisibilité des visualisations et cartographie des accidents routiers
======

*Axel Sone Kelle – BUT 3FA VCOD*

- Partie 1 : étude des règles de lisibilité 7 à 16 de [GoldenViz](https://goldenviz.org/fr/readability.html)
- Partie 2 : cartographie des accidents corporels de la circulation à **Paris en 2025**

Code et données : dossier [`TP_Accidents/`](TP_Accidents/)

---

## Partie 1 – Les règles de lisibilité (7 à 16)

| # | Règle | Problème illustré | Correction | Application dans mes graphiques |
|---|---|---|---|---|
| 7 | Étiquettes et graduations lisibles | Trop de graduations, texte minuscule, étiquettes en biais qu'on doit lire en penchant la tête. | Simplifier le graphique (moins de graduations, barres horizontales, libellés courts) plutôt que de tourner encore plus les étiquettes. | Barres horizontales pour les arrondissements (libellés « 7e » lisibles à plat), une graduation toutes les 3 h, une barre d'échelle « 2 km » au lieu d'axes en degrés sur la carte. |
| 8 | Accessibilité des couleurs | Trop de couleurs, ou des teintes trop proches, qui se confondent à l'écran, à l'impression et pour les daltoniens. | Limiter le nombre de couleurs et choisir des teintes bien distinctes. | Une seule gamme de bleus (clair → foncé) pour les quantités, et une seule couleur d'accent (orange) pour ce qui doit ressortir. Pas d'arc-en-ciel. |
| 9 | Étiquetage direct | Une légende séparée oblige l'œil à faire des allers-retours entre la courbe et la légende. | Écrire le nom de chaque série au bout ou à côté des données, surtout avec 2 à 4 séries. | « Plein jour », « Nuit », « Aube / crépuscule » sont écrits sur les courbes ; les numéros d'arrondissement sont écrits sur la carte. |
| 10 | Éviter le chartjunk | 3D, bordures épaisses, ombres, grilles denses : du bruit qui n'aide pas à lire. | Retirer tout ce qui n'aide ni à comparer ni à lire. | Pas de cadre, grille horizontale très claire seulement, pas d'axes sur la carte ni sur les barres déjà étiquetées. |
| 11 | Trop de catégories | Avec trop de catégories, comparer revient à déchiffrer des étiquettes. | Regrouper, filtrer ou découper en petits graphiques. | Les 5 modalités de luminosité regroupées en 3 (jour, aube/crépuscule, nuit) ; les 3 681 points regroupés dans une grille de carrés. |
| 12 | Trier les barres | Des barres dans le désordre empêchent de trouver vite le maximum et le minimum. | Trier les barres, sauf s'il existe déjà un ordre logique (mois, heures…). | Arrondissements triés par taux de gravité ; luminosité laissée dans l'ordre logique jour → crépuscule → nuit. |
| 13 | Surimpression des nuages de points | Les points se superposent et cachent la densité réelle et les doublons. | Transparence, *jitter*, binning hexagonal ou agrégation. | La carte n'affiche pas 3 681 points superposés : elle compte les accidents par carré d'environ 400 m (binning). |
| 14 | Précision décimale | Trop de décimales ralentissent la lecture et donnent une fausse impression de précision. | Pas plus de 2 décimales sur un axe ; adapter la précision à l'usage. | Pourcentages arrondis à l'unité pour les arrondissements, 1 décimale pour les taux de mortalité (qui sont proches de 1 %). |
| 15 | Formatage des dates | Trop d'étiquettes de temps, ou des formats trop longs, deviennent illisibles. | Moins de graduations, format court, rotation seulement en dernier recours. | Heures affichées « 0 h, 3 h, 6 h… » à plat, jours de la semaine en toutes lettres sur l'axe vertical. |
| 16 | Économie visuelle | Vouloir tout montrer en même temps noie le message principal. | Simplifier ; c'est souvent la meilleure refonte. | Un message par graphique, écrit dans le titre ; la gravité est traitée dans un graphique séparé plutôt que mélangée à la carte. |

### Exemple : le même graphique avant et après application des règles

**Avant** : couleurs arc-en-ciel sans signification (règle 8), bordures noires et grille dense (règle 10), barres non triées (règle 12), étiquettes en biais (règle 7), 4 décimales (règle 14), titre qui ne dit rien (règle 16).

![Avant](TP_Accidents/figures/5a_arrondissements_avant.png)

**Après** : barres horizontales triées, une couleur neutre et un accent sur les 4 arrondissements qui se démarquent, valeurs arrondies écrites au bout des barres, une ligne de référence (moyenne), un titre qui donne le constat.

![Après](TP_Accidents/figures/5b_arrondissements_apres.png)

---

## Partie 2 – Cartographie des accidents corporels à Paris (2025)

### 1. Données

Source : [Bases de données annuelles des accidents corporels de la circulation routière](https://www.data.gouv.fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025) (ONISR, fichier BAAC), **année 2025**.

La base contient quatre fichiers reliés par l'identifiant `Num_Acc`. J'en utilise deux :

| Fichier | Lignes (France) | Variables utilisées |
|---|---|---|
| `caract-2025.csv` | 55 095 accidents | `jour`, `mois`, `hrmn` (heure), `lum` (luminosité), `dep`, `com`, `lat`, `long` |
| `usagers-2025.csv` | une ligne par personne impliquée | `grav` (gravité pour chaque usager) |

Périmètre : **Paris (département 75), soit 3 681 accidents corporels**. C'est le département d'Île-de-France qui en compte le plus (devant la Seine-Saint-Denis avec 2 355 et les Hauts-de-Seine avec 2 289).

### 2. Nettoyage et variables retenues

- **Séparateur et types** : fichiers séparés par `;` et lus en texte, pour garder les zéros au début de codes comme `75` ou `08`.
- **Coordonnées** : `lat` et `long` sont écrites à la française (`48,87054`). Je remplace la virgule par un point avant de les convertir en nombres. À Paris, aucune coordonnée ne manque et aucune ne tombe hors de la ville (contrôle par un cadre 48,80–48,91 N / 2,22–2,48 E).
- **Heure** : `hrmn` (`"17:30"`) devient une heure entière (17).
- **Jour de la semaine** : calculé à partir de `jour`, `mois` et `an`.
- **Gravité de l'accident** : la gravité est donnée pour chaque usager. Je garde pour chaque accident **la plus grave** (tué > hospitalisé > blessé léger > indemne). Un accident est dit *grave* s'il y a au moins un hospitalisé ou un tué.
- **Arrondissement** : code commune INSEE `751xx` → arrondissement `xx`.
- **Luminosité** : les 5 codes BAAC sont regroupés en 3 classes : plein jour (1), aube/crépuscule (2), nuit (3, 4, 5).

Le script [`preparation_donnees.py`](TP_Accidents/preparation_donnees.py) fait toutes ces étapes à partir des fichiers bruts et écrit les tables agrégées du dossier [`data/`](TP_Accidents/data/). Le script [`visualisations.py`](TP_Accidents/visualisations.py) produit les figures (Pandas + Matplotlib).

### 3. Carte de la répartition géographique

![Carte de densité des accidents à Paris en 2025](TP_Accidents/figures/1_carte_densite_paris_2025.png)

**Choix graphiques**
- 3 681 points se superposeraient au centre (**règle 13**) : je compte donc les accidents dans une grille de carrés d'environ 400 m × 400 m (623 carrés non vides).
- Couleur **séquentielle en une seule teinte** (bleu clair = peu, bleu foncé = beaucoup), plafonnée à « 25 et + » pour que quelques carrés extrêmes n'écrasent pas le reste (**règle 8**).
- Les **32 accidents mortels** sont ajoutés en orange, la seule couleur d'accent, avec un contour blanc pour rester visibles sur le bleu foncé.
- Les arrondissements sont étiquetés directement sur la carte (**règle 9**), et une barre d'échelle de 2 km remplace les axes en degrés (**règles 7 et 10**).
- Le titre donne le constat au lieu de décrire le graphique (**règle 16**).

### 4. Seconde visualisation : comparer selon l'heure, le jour et la luminosité

![Accidents par heure selon la luminosité](TP_Accidents/figures/2_heure_luminosite.png)

![Accidents par jour de la semaine et par heure](TP_Accidents/figures/3_heatmap_jour_heure.png)

![Gravité selon la luminosité](TP_Accidents/figures/4_gravite_luminosite.png)

**Choix graphiques**
- Courbes avec **étiquetage direct** et aucune légende séparée (**règle 9**) ; 5 modalités de luminosité regroupées en 3 (**règle 11**).
- Heures affichées toutes les 3 h, au format court et à plat (**règle 15**).
- Carte de chaleur jour × heure dans la même gamme de bleus que la carte, avec un trait blanc qui sépare la semaine du week-end.
- Pour la gravité, deux petits graphiques côte à côte, chacun avec sa propre échelle, plutôt qu'un graphique à deux axes. Les pourcentages ont 1 décimale (**règle 14**) et l'effectif est rappelé entre parenthèses, car il y a peu d'accidents mortels.

### 5. Règles de lisibilité appliquées (récapitulatif)

| Règle | Où |
|---|---|
| 7 – Étiquettes lisibles | Barres horizontales (fig. 5b), échelle en km (fig. 1), graduations toutes les 3 h (fig. 2 et 3) |
| 8 – Couleurs accessibles | Une gamme de bleus + un seul accent orange dans toutes les figures |
| 9 – Étiquetage direct | Courbes (fig. 2), arrondissements sur la carte (fig. 1), valeurs au bout des barres (fig. 4 et 5b) |
| 10 – Pas de chartjunk | Pas de cadre ni de 3D, grille légère ou absente |
| 11 – Trop de catégories | Luminosité 5 → 3 classes, points → grille |
| 12 – Barres triées | Fig. 5b triée ; fig. 4 dans l'ordre logique jour → nuit |
| 13 – Surimpression | Binning en carrés de ~400 m sur la carte |
| 14 – Décimales | Unité (fig. 5b), 1 décimale (fig. 4) |
| 15 – Dates | Heures en format court, sans rotation |
| 16 – Économie visuelle | Un message par figure, écrit dans le titre |

### 6. Interprétation des résultats

- **Où ?** Les accidents sont plus nombreux au centre (1er à 4e, limite des 10e et 11e vers République) et le long de grands axes, qui ressortent en carrés foncés alignés. Le **16e** compte le plus d'accidents (424) et le plus de tués (8) : c'est un grand arrondissement, traversé par le périphérique et le bois de Boulogne. Les accidents mortels sont dispersés dans toute la ville, plutôt vers l'extérieur que dans l'hypercentre.
- **Quand ?** En semaine, le pic est le matin entre 9 h et 10 h (62 accidents sur l'année pour le seul créneau du mercredi 9 h–10 h). Le volume reste élevé jusqu'à 19 h. Le week-end, le matin est calme mais **les nuits de 0 h à 6 h comptent environ deux fois plus d'accidents** que les nuits de semaine (84 par nuit contre 43). Le dimanche est le jour le plus calme (377 accidents, contre environ 600 du mardi au jeudi).
- **Avec quelle lumière ?** Près d'un accident sur trois a lieu de nuit (1 064 sur 3 681). La part d'accidents graves est presque la même de jour et de nuit (environ 10 %), mais **la part d'accidents mortels est 1,7 fois plus élevée la nuit** (1,2 % contre 0,7 %). Il faut rester prudent : cela repose sur 32 accidents mortels seulement.
- **Gravité par arrondissement :** dans les 3e, 4e, 7e et 8e, 16 à 20 % des accidents font au moins un hospitalisé ou un tué, soit environ deux fois la moyenne parisienne (10 %). Hypothèse : les 7e et 8e ont de grands axes plus rapides (quais, Champs-Élysées, Concorde) ; les données ne permettent pas de le vérifier ici. L'écart des 3e et 4e repose sur de petits effectifs (73 et 105 accidents).

**Limites.** Une seule année, et des comptes bruts : un carré ou un arrondissement avec beaucoup de circulation aura forcément plus d'accidents. Pour aller plus loin, il faudrait rapporter les accidents au trafic ou à la longueur de voirie, et comparer plusieurs années.
