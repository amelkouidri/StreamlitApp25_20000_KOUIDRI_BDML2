Cartographie interactive des pathologies en France (2020–2023)
Tableau de bord Streamlit – Projet étudiant EFREI Paris (BDML)

Autrice : Amel Kouidri

1. Introduction

Le suivi des pathologies chroniques en France représente un enjeu essentiel pour la compréhension de l’état de santé de la population. Les données issues de la Cartographie des pathologies et des dépenses de l’Assurance Maladie (CNAM) permettent d’étudier l’évolution des maladies majeures comme le diabète, les cancers, les maladies cardio-neurovasculaires ou encore les épisodes liés au Covid-19.

Ce projet vise à concevoir une application interactive en Streamlit permettant :

d’explorer l’évolution temporelle de plusieurs pathologies entre 2020 et 2023,

de comparer les profils selon le sexe et les classes d’âge,

d’analyser les disparités régionales,

d’étudier en profondeur une pathologie spécifique,

de formuler une synthèse interprétable pour orienter l’analyse.

L’objectif principal est d’adopter une démarche de data-storytelling, c’est-à-dire transformer des données brutes en une narration analytique cohérente et opérationnelle.

2. Données utilisées

Source : data.gouv.fr – Assurance Maladie (CNAM)

Période étudiée : 2020 → 2023

Nettoyage appliqué :

filtrage des pathologies majeures du dataset,

suppression des valeurs « NS » (secret statistique),

harmonisation des formats,

conversion des colonnes numériques.

Variables principales
Variable	Description
annee	Année d’observation
patho_niv1	Catégorie principale de pathologie
libelle_classe_age	Classe d’âge
libelle_sexe	Sexe
region	Code région
Ntop	Nombre de patients atteints
Npop	Population totale observée
prev	Prévalence (%) = proportion de patients atteints

Ces données couvrent l’ensemble des régimes d’assurance maladie et constituent une base robuste pour analyser des tendances sanitaires nationales et régionales.

3. Architecture et organisation de l’application

L’application est structurée en plusieurs pages, chacune dédiée à une dimension spécifique de l’analyse. Ce découpage permet une exploration progressive et logique des données.

1. Page d’accueil – Vue d’ensemble

Tendance de la prévalence entre 2020 et 2023.

Comparaison des pathologies sélectionnées.

Tableau récapitulatif par année.

Filtres interactifs (sexe, années, pathologies).

Objectif : offrir un premier niveau de lecture global.

2. Analyse par pathologie

Exploration détaillée d’une pathologie spécifique.

Evolution annuelle par sexe.

Répartition par classe d’âge.

Heatmap région × âge.

Diagrammes comparatifs interactifs.

Objectif : comprendre le profil démographique et temporel de chaque pathologie.

3. Disparités régionales

Classement des régions selon la prévalence moyenne.

Treemap pathologie × région.

Boxplots des variations inter-régions.

Facettes pour comparer les régions.

Analyse de l’évolution temporelle régionale.

Objectif : mettre en lumière les différences d’exposition selon les territoires.

4. Focus thématique

Analyse complète d’une pathologie majeure (ex : diabète, cancers).

Poids relatif parmi toutes les pathologies.

Comparaison de la prévalence avec la tendance globale nationale.

Sunburst (structure sexe → âge).

Radar chart des classes d’âge.

Objectif : proposer un véritable récit analytique autour d’un enjeu sanitaire particulier.

5. Conclusion et implications

Synthèse des principales observations.

Pathologies dominantes.

Régions les plus concernées.

Répartition d’âge globale.

Analyse des territoires à forte prévalence.

Objectif : condenser l’ensemble des résultats en enseignements exploitables.

4. Technologies et bibliothèques utilisées
Analyse et traitement de données

Python 3.12

Pandas : transformation et agrégation des données

NumPy : gestion numérique complémentaire

Visualisation

Plotly : graphiques interactifs avancés (courbes, scatter, treemap, donut)

Altair : graphiques statistiques (barres, facettes, petites multiples)

Seaborn : heatmaps, boxplots

Matplotlib : radar charts et graphiques complémentaires

Folium : cartographie simplifiée

Interface et logique applicative

Streamlit : framework principal de l’application

Filtres interactifs

Multi-pages avec navigation structurée

Organisation du projet
├── app.py                         (Accueil – Vue d’ensemble)
├── pages/
│   ├── 2_Analyse_par_pathologie.py
│   ├── 3_Disparites_regionales.py
│   ├── 4_Focus_thematique.py
│   ├── 5_Conclusion_Implications.py
└── data/
    └── effectifs_trie.csv

5. Démarche de storytelling

L’application s’appuie sur une démarche narrative structurée, essentielle en analyse de données :

Étape 1 — Comprendre la situation globale

Identifier les pathologies dominantes et observer l’évolution générale.

Étape 2 — Analyser individuellement chaque pathologie

Mettre en évidence les tendances propres à chaque maladie : profils d’âge, sexe, évolution.

Étape 3 — Explorer les disparités territoriales

Observer comment les pathologies se répartissent sur le territoire français.

Étape 4 — Approfondir un enjeu sanitaire précis

Créer une narration autour d'une pathologie majeure : charge, structure démographique, évolution.

Étape 5 — Produire une synthèse exploitable

Rassembler les éléments clés pour formuler des recommandations pertinentes.

Cette approche permet de passer du diagnostic global à une analyse ciblée, la base de tout travail sérieux en santé publique.

6. Enseignements clés

Les observations varient selon les filtres appliqués, mais plusieurs tendances générales se dégagent :

Certaines pathologies chroniques conservent un niveau de prévalence élevé sur l’ensemble du territoire.

Le vieillissement de la population joue un rôle majeur dans la distribution des pathologies.

La période 2020–2023 montre l’impact de la pandémie de Covid-19 sur la structure sanitaire.

Les disparités régionales révèlent des dynamiques hétérogènes, possiblement liées à des facteurs démographiques, socio-économiques ou d’accès aux soins.

Les pathologies cardio-neurovasculaires, les maladies respiratoires et les cancers demeurent parmi les déterminants essentiels de la charge sanitaire.

7. Installation et exécution
Créer un environnement virtuel
python -m venv .venv
.venv\Scripts\activate

Installer les dépendances
pip install -r requirements.txt

Lancer l'application
streamlit run app.py

8. Conclusion

Ce projet met en évidence la richesse des données de l’Assurance Maladie ainsi que l’intérêt d'un tableau de bord interactif pour analyser des tendances sanitaires complexes.
Grâce à une approche orientée storytelling, l’application permet une navigation progressive : de l’observation globale aux disparités régionales, jusqu’à l’étude approfondie d’une pathologie spécifique.

Ce travail offre une base solide pour soutenir des analyses en santé publique, optimiser la prévention, et mieux comprendre les dynamiques épidémiologiques en France.