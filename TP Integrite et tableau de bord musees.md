Intégrité des visualisations et tableau de bord sur la fréquentation des musées
======

*Axel Sone Kelle – BUT 3FA VCOD*

- Partie 1 : étude des règles d'intégrité 17 à 25 de [GoldenViz](https://goldenviz.org/fr/integrity.html)
- Partie 2 : tableau de bord interactif Streamlit sur la **fréquentation des Musées de France (2014-2024)**

Code, données, démarche et résultats de la partie 2 : dossier [`TP_Musees/`](TP_Musees/) (voir son [README](TP_Musees/README.md)).

---

## Partie 1 – Les règles d'intégrité (17 à 25)

Une règle d'intégrité vise à ce que **la forme du graphique ne mente pas sur les données** : un même jeu de chiffres peut paraître dramatique ou anodin selon l'échelle, la couleur ou le format choisis.

| # | Règle | Problème de représentation | Conséquence sur l'interprétation | Corrections possibles |
|---|---|---|---|---|
| 17 | Échelle appropriée | Un diagramme en barres dont l'axe commence à une valeur autre que zéro (ex. axe de 48 à 52). La longueur des barres n'est plus proportionnelle aux valeurs. | Les écarts paraissent énormes : une barre peut sembler « deux fois plus grande » pour 4 % de différence. Le lecteur surestime l'effet. | Faire partir les barres de zéro. Si l'écart est petit, le dire (valeur, pourcentage) ou montrer directement la variation dans un autre graphique, au lieu de tronquer l'axe. |
| 18 | Type de graphique | Un graphique choisi pour son style plutôt que pour la donnée : camembert pour une évolution, courbe reliant des catégories sans ordre, barres pour une distribution. | Le graphique suggère une relation qui n'existe pas (une courbe entre régions laisse croire à une continuité) ou cache celle qui existe. | Choisir selon la question : courbe pour le temps, barres pour comparer des catégories, nuage de points pour une relation, histogramme pour une distribution. |
| 19 | Qualité de la palette continue | Une palette arc-en-ciel (jet, rainbow) pour une variable continue. Certaines teintes (jaune, cyan) paraissent plus claires que leurs voisines. | Le lecteur voit des « frontières » et des zones mises en avant qui n'existent pas dans les données. Lecture difficile pour les daltoniens et en noir et blanc. | Palette **séquentielle** (une teinte, du clair au foncé) pour une grandeur, palette **divergente** (deux teintes + un neutre au centre) quand il y a un point de référence (0, moyenne, indice 100). |
| 20 | Éviter les doubles axes | Deux séries avec deux échelles verticales différentes dans le même graphique. | Les croisements et les « pentes parallèles » dépendent seulement du choix des deux échelles : on peut faire apparaître ou disparaître une corrélation à volonté. | Deux graphiques côte à côte avec chacun son axe, ou ramener les deux séries à un indice commun (base 100) sur un seul axe. |
| 21 | Base des aires | Un graphique en aires dont la base ne part pas de zéro. Comme pour les barres, c'est la surface remplie qui porte le message. | La surface colorée exagère l'ampleur et les variations ; les aires empilées deviennent impossibles à lire en proportion. | Ancrer les aires sur zéro. Si seule la variation compte, utiliser une simple courbe (qui, elle, peut avoir un axe ajusté). |
| 22 | Rapport hauteur/largeur cohérent | Une même courbe affichée dans un cadre très large (elle paraît plate) ou très haut (elle paraît s'envoler). | Le format seul change le message : « stagnation » ou « explosion » pour les mêmes données. Deux graphiques de formats différents ne sont pas comparables. | Garder un format fixe et raisonnable pour les séries comparées ; viser des pentes autour de 45° pour la partie importante ; ne pas déformer un graphique pour accentuer un effet. |
| 23 | Qualité des classes d'histogramme | Un nombre de classes mal choisi : trop peu de classes (tout tient en 3 barres) ou beaucoup trop (barres en dents de scie). | Trop peu de classes cachent la forme (asymétrie, deux pics) ; trop de classes font passer le bruit pour un phénomène. | Tester plusieurs largeurs de classes, partir d'une règle (Sturges, Freedman-Diaconis), passer en échelle logarithmique pour une variable très asymétrique, laisser l'utilisateur régler le nombre de classes. |
| 24 | Cohérence des couleurs catégorielles | La même catégorie change de couleur d'un graphique à l'autre, ou une couleur vive met en avant une catégorie sans raison. | Le lecteur associe des éléments qui n'ont rien à voir, ou croit à un groupe ou à un contraste qui n'existe pas. | Une couleur = une catégorie, dans tout le document ; une couleur d'accent seulement pour ce qui est commenté, et expliquée dans le titre ou la légende. |
| 25 | Référence zéro pour les valeurs divergentes | Des valeurs positives et négatives (variations, soldes, écarts) sans ligne zéro marquée, ou dans une seule couleur. | On ne voit pas tout de suite ce qui monte et ce qui baisse ; la comparaison gains / pertes devient difficile. | Tracer une ligne zéro bien visible, utiliser deux couleurs opposées (hausse / baisse) et un axe symétrique quand c'est pertinent. |

**À retenir.** Les règles 17, 21 et 22 portent sur la **géométrie** (longueur, surface, forme), les règles 19, 24 et 25 sur la **couleur et les repères**, les règles 18, 20 et 23 sur le **choix de la forme** du graphique. Dans tous les cas, la correction consiste à rendre la perception proportionnelle aux données.

---

## Partie 2 – Tableau de bord : fréquentation des Musées de France

**Question :** comment la fréquentation des musées a-t-elle évolué et quelles différences observe-t-on entre les établissements ?

![Fréquentation totale](TP_Musees/figures/1_frequentation_totale.png)

### Résultats principaux (panel de 492 musées comparables, 2019 = référence)
1. **Un choc COVID brutal mais temporaire** : −66 % en 2020, retour au niveau d'avant-crise en 2023 et **+2,9 %** en 2024.
2. **Une reprise inégale entre régions** : Bretagne et Pays-de-la-Loire +17 %, mais Occitanie et Hauts-de-France toujours sous 2019. L'Île-de-France, la plus touristique, a subi la chute la plus forte en 2020 (indice 28).
3. **Une fréquentation extrêmement concentrée** : la moitié des musées reçoit moins de 21 000 visiteurs par an, les 10 premiers captent 57 % des entrées.
4. **La hausse globale cache des trajectoires opposées** : le Louvre perd environ 840 000 entrées par rapport à 2019, d'autres grands musées parisiens en gagnent ; le musée médian ne progresse que de quelques pourcents, et les petits musées reculent.
5. **Piège des données repéré** : sans traitement, la reprise paraît de +7,5 %. Une partie vient d'un **changement de mode de déclaration** (le Muséum national d'histoire naturelle déclare depuis 2022 un total cumulé pour plusieurs galeries) et de musées rouverts après travaux. Le tableau de bord exclut ces ruptures de série par défaut.

### Règles d'intégrité appliquées
Les **9 règles** de la partie 1 sont appliquées ; le détail figure dans le [README du tableau de bord](TP_Musees/README.md#règles-dintégrité-appliquées) et dans l'onglet « Méthode & intégrité » de l'application.

### Lancer l'application
```bash
cd TP_Musees
pip install -r requirements.txt
streamlit run app.py
```
