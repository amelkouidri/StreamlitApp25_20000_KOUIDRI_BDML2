import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import altair as alt
import matplotlib.pyplot as plt

# ----------------------------------------------------
# CONFIG GLOBALE
# ----------------------------------------------------
st.set_page_config(
    page_title="Cartographie des pathologies en France",
    page_icon="🩺",
    layout="wide"
)


@st.cache_data
def load_data():
    df = pd.read_csv(
        "data/effectifs_trie.csv",
        sep=";",
        encoding="utf-8"
    )
    # Colonnes numériques
    for col in ["Ntop", "Npop", "prev"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


df = load_data()

# ----------------------------------------------------
# PAGE 1 = INTRO + VUE D’ENSEMBLE FRANCE
# (les autres pages seront dans le dossier /pages)
# ----------------------------------------------------

st.title("🩺 Cartographie des pathologies en France (2020-2023)")

st.markdown(
    """
**Entre 2020 et 2023, le système de santé français a dû gérer à la fois la vague de Covid-19
et le poids des grandes pathologies chroniques (cancers, diabète, maladies cardio-neurovasculaires, respiratoires, etc.).  
Ce tableau de bord raconte cette histoire à partir des données de l’Assurance Maladie :  
qui est malade, où, et comment la situation évolue dans le temps.**

L’objectif de cette première page est de donner une **vue d’ensemble nationale** :
combien de patients sont pris en charge, quelles pathologies dominent, et quelles grandes
tendances se dessinent depuis 2020.

Les pages suivantes (Analyse par pathologie, Disparités régionales, Focus thématique, Conclusion)
entreront progressivement dans le détail.
"""
)

# ----------------------------------------------------
# 1. FILTRES GLOBAUX (EN HAUT DE LA PAGE)
# ----------------------------------------------------
st.subheader("🎛 Filtres globaux")

c1, c2, c3 = st.columns(3)

with c1:
    annees = sorted(df["annee"].unique())
    annees_selection = st.multiselect(
        "Années",
        options=annees,
        default=annees,
    )

with c2:
    pathologies = sorted(df["patho_niv1"].unique())
    pathos_selection = st.multiselect(
        "Pathologies (niveau 1)",
        options=pathologies,
        default=pathologies,
    )

with c3:
    sexes = sorted(df["libelle_sexe"].unique())
    sexes_selection = st.multiselect(
        "Sexe",
        options=sexes,
        default=sexes,  # tous par défaut
    )

df_filtre = df[
    df["annee"].isin(annees_selection)
    & df["patho_niv1"].isin(pathos_selection)
    & df["libelle_sexe"].isin(sexes_selection)
]

if df_filtre.empty:
    st.warning("Aucune donnée ne correspond à ces filtres. élargis ta sélection.")
    st.stop()

# ----------------------------------------------------
# 2. KPI HEADER
# ----------------------------------------------------
st.subheader("📊 Indicateurs nationaux (après filtres)")

col1, col2, col3 = st.columns(3)

total_patients = int(df_filtre["Ntop"].sum())
total_population = int(df_filtre["Npop"].sum())
prev_moy = df_filtre["prev"].mean()

# Pathologie la plus fréquente = celle avec le plus de patients
top_patho = (
    df_filtre.groupby("patho_niv1")["Ntop"].sum().idxmax()
    if not df_filtre.empty
    else "N/A"
)

col1.metric(
    "Nombre total de patients",
    f"{total_patients:,}".replace(",", " "),
)

col2.metric(
    "Population couverte",
    f"{total_population:,}".replace(",", " "),
)

col3.metric(
    "Prévalence moyenne",
    f"{prev_moy:.2f} %",
)

st.markdown(
    f"**🧬 Pathologie dominante sur la sélection actuelle : `{top_patho}`**"
)

st.markdown("---")

# ----------------------------------------------------
# 3. VISU 1 – LINE CHART (PLOTLY)
#    Évolution temporelle par pathologie
# ----------------------------------------------------
st.subheader("📈 Évolution de la prévalence par pathologie (Plotly)")

df_time = (
    df_filtre
    .groupby(["annee", "patho_niv1"], as_index=False)["prev"]
    .mean()
    .sort_values("annee")
)

fig_line = px.line(
    df_time,
    x="annee",
    y="prev",
    color="patho_niv1",
    markers=True,
    labels={
        "annee": "Année",
        "prev": "Prévalence moyenne (%)",
        "patho_niv1": "Pathologie",
    },
)

st.plotly_chart(fig_line, use_container_width=True)

# ----------------------------------------------------
# 4. VISU 2 – STACKED BAR (ALTAIR)
#    Répartition des pathologies une année donnée
# ----------------------------------------------------
st.subheader("📊 Répartition des pathologies pour une année donnée (Altair)")

annee_focus = st.selectbox(
    "Choisir une année pour le zoom",
    options=annees,
    index=len(annees) - 1,  # dernière année par défaut
)

df_focus = df_filtre[df_filtre["annee"] == annee_focus].copy()
df_focus_grp = (
    df_focus
    .groupby("patho_niv1", as_index=False)["Ntop"]
    .sum()
)

total_patients_focus = df_focus_grp["Ntop"].sum()
df_focus_grp["part"] = df_focus_grp["Ntop"] / total_patients_focus * 100

chart_alt = (
    alt.Chart(df_focus_grp)
    .mark_bar()
    .encode(
        x=alt.X("patho_niv1:N", title="Pathologie"),
        y=alt.Y("part:Q", title="Part des patients (%)"),
        tooltip=["patho_niv1", alt.Tooltip("part:Q", format=".1f")],
    )
    .properties(height=400)
)

st.altair_chart(chart_alt, use_container_width=True)

st.markdown(
    f"En **{annee_focus}**, les pathologies affichées représentent l'ensemble des patients filtrés. "
    "Ce graphique montre la **part relative** de chaque pathologie dans le nombre total de patients."
)

# ----------------------------------------------------
# 5. VISU 3 – BAR MATPLOTLIB
#    Patients totaux par année (toutes pathologies)
# ----------------------------------------------------
st.subheader("📉 Nombre total de patients par année (Matplotlib)")

df_year_patients = (
    df_filtre
    .groupby("annee", as_index=False)["Ntop"]
    .sum()
    .sort_values("annee")
)

fig, ax = plt.subplots()
ax.bar(df_year_patients["annee"], df_year_patients["Ntop"])
ax.set_xlabel("Année")
ax.set_ylabel("Nombre de patients")
ax.set_title("Patients pris en charge par année (toutes pathologies filtrées)")

st.pyplot(fig)

# ----------------------------------------------------
# 6. APERÇU DES DONNÉES
# ----------------------------------------------------
with st.expander("🔍 Aperçu des données filtrées (échantillon)"):
    st.dataframe(df_filtre.head(200))

