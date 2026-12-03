# Tableau de bord – Fréquentation des Musées de France (2014-2024)

*Axel Sone Kelle – BUT 3FA VCOD – Exercice « Intégrité des visualisations », partie 2*

**Question d'analyse :** comment la fréquentation des musées a-t-elle évolué, et quelles différences observe-t-on entre les établissements ?

Application **Python / Streamlit / Plotly**.

---

## Lancer l'application

```bash
cd TP_Musees
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501. Les données sont incluses dans le dépôt (`data/`), aucune connexion n'est nécessaire.

| Fichier | Rôle |
|---|---|
| `app.py` | Application Streamlit (filtres, 5 onglets, graphiques, textes d'interprétation) |
| `data_prep.py` | Chargement, nettoyage, construction du panel constant et détection des ruptures de série |
| `data/frequentation-musees-de-france.csv` | Données brutes du Ministère de la Culture (séparateur `;`) |
| `figures/` | Captures des graphiques utilisées dans ce README |

---

## 1. Données

Source : Ministère de la Culture, [Fréquentation des Musées de France](https://www.data.gouv.fr/datasets/frequentation-des-musees-de-france-1) (data.gouv.fr, licence ouverte), fichier `frequentation-des-musees-de-france.csv`.

- 12 291 lignes : **une ligne par musée et par année**, de 2014 à 2024.
- Variables utilisées : `IDPatrimostat` (identifiant du musée), `nom_du_musee`, `ville`, `region`, `annee`, `total`, `payant`, `gratuit`.

## 2. Démarche

### Nettoyage (`data_prep.py`)
- Suppression de **2 doublons** (même musée, même année).
- Un **libellé unique** par musée (nom le plus récent + ville ; identifiant ajouté si deux musées ont le même libellé).
- Les fréquentations nulles (musée fermé, ou entrées comptées avec un autre musée : colonne `lien_avec`) restent dans les sommes, mais sont **exclues des médianes et des histogrammes**.

### Deux problèmes de comparabilité traités
1. **L'échantillon change chaque année** : entre 1 040 et 1 170 musées déclarent leur fréquentation selon l'année. Comparer des totaux bruts mélangerait l'évolution des visites et l'évolution de l'échantillon. → **Panel constant** : 611 musées présents les 11 années, avec des entrées en 2019 et en 2024.
2. **Ruptures de série** : certains musées changent de façon de déclarer. Exemple : à partir de 2022, le Muséum national d'histoire naturelle (Paris) déclare un **total cumulé** pour plusieurs galeries, comptées séparément avant. Sa « hausse » de 1,3 million d'entrées n'est pas un afflux de visiteurs. → Sont signalés les musées du panel qui ont 0 entrée une année hors COVID (travaux) ou dont l'année la plus forte dépasse 4 fois l'année la plus faible (hors 2020-2021). **119 musées** sont concernés ; ils sont exclus par défaut, ce qui laisse **492 musées**.

Sans ces deux précautions, la reprise 2019-2024 affichée serait de **+7,5 %** au lieu de **+2,9 %**. La case « Exclure les ruptures de série » de l'application permet de le vérifier.

### Indice base 100 = 2019
2019 est la dernière année avant la crise sanitaire : c'est la référence naturelle pour mesurer la chute et la reprise, et elle permet de comparer des musées ou des régions de tailles très différentes.

## 3. Le tableau de bord

**Filtres (barre latérale)** : périmètre (panel constant ou tous les musées déclarants), exclusion des ruptures de série, choix des régions. Les indicateurs clés et tous les onglets se mettent à jour.

| Onglet | Contenu | Interactions |
|---|---|---|
| 📈 Évolution | Courbe de fréquentation totale, aires payant / gratuit, part de la gratuité | Bascule entrées / indice base 100 |
| 🗺️ Territoires | Variation 2024 / 2019 par région, poids de chaque région, carte de chaleur région × année | Choix de l'année |
| 🏛️ Établissements | Histogramme de la fréquentation, courbe de concentration, top 15, plus fortes hausses / baisses, variation médiane par taille | Choix de l'année, nombre de classes de l'histogramme |
| 🔍 Comparer des musées | Courbes de 1 à 6 musées au choix + tableau des valeurs | Recherche de musée, entrées / indice |
| ✅ Méthode & intégrité | Choix méthodologiques et règles appliquées | – |

Chaque onglet se termine par un encadré **« Lecture »** dont les chiffres sont recalculés selon les filtres.

## 4. Résultats et interprétation

*Chiffres sur le panel de 492 musées comparables, toutes régions.*

### Un choc brutal mais temporaire
![Fréquentation totale](figures/1_frequentation_totale.png)

Avant la crise, la fréquentation fluctue sans tendance nette (creux en 2015-2016, probablement lié au recul du tourisme après les attentats de 2015, puis remontée). En **2020, elle chute de 66 %** avec les fermetures sanitaires, et 2021 reste très bas (43 % du niveau de 2019). Le rattrapage est rapide : 90 % du niveau de 2019 en 2022, **dépassement en 2023** (+1,7 %) et **+2,9 % en 2024**.

![Payant et gratuit](figures/2_payant_gratuit.png) ![Part gratuite](figures/3_part_gratuite.png)

La part de la gratuité passe d'environ 41 % à 46 % en 2020-2021 : les entrées payantes (souvent touristiques) ont davantage chuté que les entrées gratuites (scolaires, publics locaux, gratuités). En 2024, elle est revenue à 41 % : la structure des publics a retrouvé son équilibre d'avant-crise.

### Des territoires qui ne repartent pas au même rythme
![Reprise par région](figures/4_reprise_regions.png)

![Carte de chaleur des régions](figures/5_heatmap_regions.png)

- **L'Île-de-France concentre 65 % des entrées** du panel. C'est aussi la région la plus touchée en 2020 (indice 28, contre 38 à 54 dans les autres régions de métropole) : ses musées dépendent fortement des touristes internationaux, qui ont disparu.
- En 2024, **Bretagne et Pays-de-la-Loire** dépassent 2019 de 17 %, mais la carte de chaleur montre que leur hausse avait commencé **avant** la crise (indice autour de 80 en 2014) : c'est une tendance de fond, pas seulement un rebond.
- **Occitanie, Hauts-de-France et Auvergne-Rhône-Alpes** n'ont pas encore retrouvé leur niveau de 2019.
- Les régions d'outre-mer ont trop peu de musées dans le panel pour une interprétation fiable : elles sont exclues du graphique des variations (moins de 5 musées).

### Une fréquentation très concentrée sur quelques établissements
![Distribution](figures/6_histogramme.png) ![Concentration](figures/7_concentration.png)

La distribution est très asymétrique (d'où l'échelle logarithmique) : **la moitié des musées reçoit moins de 21 000 visiteurs** par an, la moyenne (108 000) est tirée vers le haut par quelques géants. **Les 10 premiers musées captent 57 % des entrées**, presque tous parisiens ou franciliens (Louvre, Versailles, Orsay, Centre Pompidou…).

### Une hausse globale qui cache des trajectoires opposées
![Hausses et baisses](figures/8_hausses_baisses.png) ![Médiane par taille](figures/9_mediane_taille.png)

- Le solde net 2019-2024 (+1,5 million d'entrées) est faible comparé aux mouvements individuels : le **Louvre perd environ 840 000 entrées** (−9 %), pendant que le Petit Palais, le musée des Arts décoratifs ou Versailles en gagnent plusieurs centaines de milliers.
- Seuls **52 % des musées** ont plus de visiteurs en 2024 qu'en 2019.
- Le **musée médian** varie peu dans chaque classe de taille, et les **petits musées** (moins de 7 000 entrées en 2019) reculent (−6 % en médiane) alors que les musées moyens et grands progressent de 2 à 4 %.

**Conclusion.** La fréquentation des musées a surmonté le choc de la crise sanitaire : elle dépasse légèrement son niveau de 2019. Mais ce chiffre national résume mal la réalité : la fréquentation est dominée par une poignée d'établissements franciliens, la reprise varie fortement selon les régions, et une moitié des musées, en particulier les plus petits, n'a pas retrouvé son public.

**Limites.** Les fréquentations sont déclaratives ; certaines sont cumulées entre plusieurs musées d'un même site. Le seuil de rupture (×4) est un choix de méthode : il retire aussi des musées qui ont réellement changé (réouverture après travaux). Enfin, le panel constant ne dit rien des musées qui ont ouvert ou fermé pendant la période.

## Règles d'intégrité appliquées

| Règle | Application dans le tableau de bord |
|---|---|
| **17 – Échelle appropriée** | Toutes les barres (régions, top 15, histogramme) et les courbes de fréquentation partent de zéro : la chute de 2020 est montrée à sa vraie taille, sans exagérer les fluctuations d'avant-crise. |
| **18 – Type de graphique** | Courbes pour le temps, barres horizontales triées pour les régions et les musées, histogramme pour la distribution, courbe de concentration pour l'inégalité, carte de chaleur pour région × année. |
| **19 – Palette continue** | Carte de chaleur en palette **divergente** rouge → gris → bleu, centrée sur l'indice 100 (= niveau 2019) ; aucun arc-en-ciel. |
| **20 – Pas de double axe** | La part de la gratuité (en %) a son propre graphique au lieu d'un second axe sur le graphique des entrées ; la comparaison de musées de tailles différentes passe par un indice base 100 sur un seul axe. |
| **21 – Base des aires** | Les aires empilées payant / gratuit sont ancrées sur zéro. |
| **22 – Rapport hauteur/largeur** | Hauteur fixe commune (380 px) pour les séries temporelles, sur toute la largeur de la page ; la forme des courbes ne dépend pas d'un réglage graphique. |
| **23 – Classes d'histogramme** | Histogramme en échelle logarithmique (distribution très asymétrique), nombre de classes réglable de 5 à 60, avec une aide qui explique l'effet du choix. |
| **24 – Couleurs catégorielles** | Bleu = Île-de-France, gris = autres régions, orange = gratuité, partout. Dans « Comparer des musées », chaque musée garde sa couleur quand on en ajoute ou en retire un. Palette testée pour le daltonisme. |
| **25 – Référence zéro** | Variations par région, hausses / baisses par musée et variation médiane par taille : ligne zéro marquée, rouge pour les baisses, bleu pour les hausses. Ligne « niveau 2019 » sur les graphiques en indice. |
