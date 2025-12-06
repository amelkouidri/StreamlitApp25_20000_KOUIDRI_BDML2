import streamlit as st
import pandas as pd
import numpy as np

import plotly.express as px
import matplotlib.pyplot as plt
import altair as alt


# ----------------------------------------------------
# CHARGEMENT DES DONNÉES
# ----------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(
        "data/effectifs_trie.csv",
        sep=";",
        encoding="utf-8"
    )
    for col in ["Ntop", "Npop", "prev"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


df = load_data()

# ----------------------------------------------------
# TITRE & INTRO
# ----------------------------------------------------
st.title("🧾 Conclusion et implications")

st.markdown(
    """
Cette page propose une synthèse des principaux résultats observés dans le tableau de bord.
L’objectif est de résumer les tendances générales en termes de charge de morbidité :

- quelles pathologies concentrent le plus de patients,
- quelles régions apparaissent les plus touchées,
- quels profils d’âge sont les plus représentés.

Les filtres ci-dessous permettent de définir le périmètre de cette synthèse.
"""
)

# ----------------------------------------------------
# FILTRES GLOBAUX
# ----------------------------------------------------
st.subheader("Filtres de synthèse")

c1, c2 = st.columns(2)

with c1:
    annees = sorted(df["annee"].unique())
    annees_selection = st.multiselect(
        "Années",
        options=annees,
        default=annees,
    )

with c2:
    sexes = sorted(df["libelle_sexe"].unique())
    sexes_selection = st.multiselect(
        "Sexe",
        options=sexes,
        default=sexes,
    )

if not annees_selection:
    st.warning("Merci de sélectionner au moins une année.")
    st.stop()

df_filtre = df[
    df["annee"].isin(annees_selection)
    & df["libelle_sexe"].isin(sexes_selection)
].copy()

if df_filtre.empty:
    st.warning("Aucune donnée avec ces filtres.")
    st.stop()

st.markdown(
    f"Périmètre de la synthèse : années {min(annees_selection)}–{max(annees_selection)}, sexe : {', '.join(sexes_selection)}."
)

# ----------------------------------------------------
# 1. SYNTHÈSE GLOBALE – KPIs & TOP PATHOLOGIES
# ----------------------------------------------------
st.subheader("1. Pathologies les plus fréquentes")

col1, col2, col3 = st.columns(3)

total_patients = int(df_filtre["Ntop"].sum())
total_pop = int(df_filtre["Npop"].sum())
prev_moy = df_filtre["prev"].mean()

col1.metric("Patients (toutes pathologies)", f"{total_patients:,}".replace(",", " "))
col2.metric("Population couverte", f"{total_pop:,}".replace(",", " "))
col3.metric("Prévalence moyenne globale", f"{prev_moy:.2f} %")

df_top_patho = (
    df_filtre
    .groupby("patho_niv1", as_index=False)["Ntop"]
    .sum()
    .sort_values("Ntop", ascending=False)
)

fig_top_patho = px.bar(
    df_top_patho,
    x="patho_niv1",
    y="Ntop",
    labels={
        "patho_niv1": "Pathologie (niveau 1)",
        "Ntop": "Nombre de patients",
    },
)
st.plotly_chart(fig_top_patho, use_container_width=True)

st.markdown(
    """
Ce graphique met en évidence les pathologies qui rassemblent le plus grand nombre de patients
dans le périmètre sélectionné. Il permet d’identifier les principaux contributeurs à la charge globale
de morbidité.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 2. RÉGIONS LES PLUS PRÉVALENTES
# ----------------------------------------------------
st.subheader("2. Disparités régionales")

df_region = (
    df_filtre
    .groupby("region", as_index=False)["prev"]
    .mean()
    .sort_values("prev", ascending=False)
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("Régions présentant les prévalences moyennes les plus élevées (Top 5)")
    st.dataframe(df_region.head(5).reset_index(drop=True))

with col2:
    st.markdown("Régions présentant les prévalences moyennes les plus faibles (5 dernières)")
    st.dataframe(df_region.tail(5).sort_values("prev").reset_index(drop=True))

fig_region = px.bar(
    df_region,
    x="region",
    y="prev",
    labels={"region": "Code région", "prev": "Prévalence moyenne (%)"},
    title="Prévalence moyenne par région (toutes pathologies sélectionnées)",
)
st.plotly_chart(fig_region, use_container_width=True)

st.markdown(
    """
Les écarts de prévalence moyenne entre régions illustrent l’existence de disparités territoriales.
Certaines régions se situent durablement au-dessus de la moyenne, ce qui peut signaler des besoins
spécifiques en matière de prévention ou d’offre de soins.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 3. PROFIL D’ÂGE – SYNTHÈSE
# ----------------------------------------------------
st.subheader("3. Répartition par classe d'âge")

df_age = (
    df_filtre
    .groupby("libelle_classe_age", as_index=False)["Ntop"]
    .sum()
)

df_age["libelle_classe_age"] = pd.Categorical(
    df_age["libelle_classe_age"],
    categories=sorted(df["libelle_classe_age"].unique()),
    ordered=True,
)
df_age = df_age.sort_values("libelle_classe_age")

fig_age, ax = plt.subplots(figsize=(8, 4))
ax.bar(df_age["libelle_classe_age"], df_age["Ntop"])
ax.set_xlabel("Classe d'âge")
ax.set_ylabel("Nombre de patients (toutes pathologies)")
ax.set_title("Répartition des patients par classe d'âge")
plt.xticks(rotation=45, ha="right")
st.pyplot(fig_age)
plt.clf()

st.markdown(
    """
Cette représentation permet d’identifier les classes d’âge qui concentrent le plus de patients.
Elle met en évidence le rôle du vieillissement ou, au contraire, la présence de pathologies déjà marquées
chez des groupes d’âge plus jeunes.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 4. PATHOLOGIES DANS LES RÉGIONS À FORTE PRÉVALENCE
# ----------------------------------------------------
st.subheader("4. Pathologies dominantes dans les régions à forte prévalence globale")

prev_median = df_region["prev"].median()
regions_haut_risque = df_region[df_region["prev"] >= prev_median]["region"].tolist()

df_risque = df_filtre[df_filtre["region"].isin(regions_haut_risque)].copy()

df_risque_patho = (
    df_risque
    .groupby("patho_niv1", as_index=False)["Ntop"]
    .sum()
    .sort_values("Ntop", ascending=False)
)

chart_risque = (
    alt.Chart(df_risque_patho)
    .mark_bar()
    .encode(
        x=alt.X("patho_niv1:N", title="Pathologie"),
        y=alt.Y("Ntop:Q", title="Patients dans les régions à forte prévalence"),
        tooltip=["patho_niv1", "Ntop"],
    )
    .properties(
        height=400,
        title="Pathologies les plus fréquentes dans les régions à forte prévalence globale",
    )
)

st.altair_chart(chart_risque, use_container_width=True)

st.markdown(
    """
En se limitant aux régions où la prévalence globale est supérieure ou égale à la médiane,
ce graphique montre quelles pathologies contribuent le plus au nombre de patients dans ces territoires.
Il fournit une indication sur la nature des enjeux de santé dans les zones les plus exposées.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 5. APERÇU DES DONNÉES UTILISÉES
# ----------------------------------------------------
st.subheader("5. Aperçu des données utilisées pour la synthèse")

st.markdown(
    """
Le tableau ci-dessous présente un extrait des données agrégées après application des filtres.
"""
)

with st.expander("Afficher un extrait des données filtrées"):
    st.dataframe(df_filtre.head(300))
