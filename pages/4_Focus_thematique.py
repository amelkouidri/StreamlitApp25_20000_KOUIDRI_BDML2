import streamlit as st
import pandas as pd
import numpy as np

import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt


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
st.title("🎯 Focus thématique sur une pathologie")

st.markdown(
    """
**Cette page propose une analyse "storytelling" centrée sur une pathologie.  
L'idee est de raconter une histoire complete :**

- Quel est le **poids** de cette pathologie par rapport à toutes les autres ?
- Comment sa prévalence a-t-elle évolué depuis 2020 ?
- Quels sont les **profils démographiques** les plus concernés ?
- En quoi cette pathologie se distingue-t-elle des autres ?

On va choisir une pathologie, puis dérouler les visualisations pour suivre cette histoire.
"""
)

# ----------------------------------------------------
# CHOIX DU FOCUS
# ----------------------------------------------------
st.subheader("🎛 Choix du focus")

pathologies = sorted(df["patho_niv1"].unique())

scenarios_importants = [
    "Diabète",
    "Cancers",
    "Hospitalisation pour Covid-19",
    "Maladies cardioneurovasculaires",
    "Maladies respiratoires chroniques (hors mucoviscidose)",
]

options_scenario = [p for p in scenarios_importants if p in pathologies]
if not options_scenario:
    options_scenario = pathologies

scenario = st.selectbox(
    "Choisir une pathologie à analyser en profondeur :",
    options=options_scenario,
)

annees = sorted(df["annee"].unique())
annees_selection = st.multiselect(
    "Années à considérer",
    options=annees,
    default=annees,
)

if not annees_selection:
    st.warning("Merci de sélectionner au moins une année.")
    st.stop()

df_focus = df[df["annee"].isin(annees_selection)].copy()

df_patho = df_focus[df_focus["patho_niv1"] == scenario].copy()
df_autres = df_focus[df_focus["patho_niv1"] != scenario].copy()

if df_patho.empty:
    st.warning("Pas de données pour cette pathologie avec ces filtres.")
    st.stop()

st.markdown(
    f"""
### 🧬 Pathologie étudiée : **{scenario}**

Nous allons comparer **{scenario}** au reste des pathologies, sur la période
**{min(annees_selection)}–{max(annees_selection)}**.
"""
)

# ----------------------------------------------------
# 1️⃣ POIDS DE LA PATHOLOGIE
# ----------------------------------------------------
st.subheader("1️⃣ Poids de la pathologie parmi l'ensemble des patients")

total_patients_patho = int(df_patho["Ntop"].sum())
total_patients_autres = int(df_autres["Ntop"].sum())
total_general = total_patients_patho + total_patients_autres

part_patho = (
    total_patients_patho / total_general * 100
    if total_general > 0
    else 0
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Patients pour la pathologie",
    f"{total_patients_patho:,}".replace(",", " "),
)

col2.metric(
    "Patients pour les autres pathologies",
    f"{total_patients_autres:,}".replace(",", " "),
)

col3.metric(
    "Part de cette pathologie",
    f"{part_patho:.1f} % de tous les patients",
)

# Donut chart
labels = [scenario, "Autres pathologies"]
values = [total_patients_patho, total_patients_autres]

fig_donut = go.Figure(
    data=[
        go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            textinfo="label+percent",
        )
    ]
)
fig_donut.update_layout(
    title=f"Poids de {scenario} parmi tous les patients (patients filtrés)",
)

st.plotly_chart(fig_donut, use_container_width=True)

st.markdown(
    """
 Lecture : ce graphique montre la part que représente cette pathologie
dans l'ensemble des patients pris en charge (dans la période sélectionnée).  
Un poids important indique un enjeu majeur de santé publique.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 2️⃣ EVOLUTION VS AUTRES PATHOLOGIES
# ----------------------------------------------------
st.subheader("2️⃣ Évolution temporelle : pathologie vs reste des pathologies")

df_patho_year = (
    df_patho
    .groupby("annee", as_index=False)["prev"]
    .mean()
    .rename(columns={"prev": "prev_patho"})
)

df_autres_year = (
    df_autres
    .groupby("annee", as_index=False)["prev"]
    .mean()
    .rename(columns={"prev": "prev_autres"})
)

df_comp = pd.merge(df_patho_year, df_autres_year, on="annee", how="inner")
df_comp = df_comp[df_comp["annee"].isin(annees_selection)]

fig_comp = go.Figure()

fig_comp.add_trace(
    go.Scatter(
        x=df_comp["annee"],
        y=df_comp["prev_patho"],
        mode="lines+markers",
        name=scenario,
    )
)
fig_comp.add_trace(
    go.Scatter(
        x=df_comp["annee"],
        y=df_comp["prev_autres"],
        mode="lines+markers",
        name="Autres pathologies (moyenne)",
        line=dict(dash="dash"),
    )
)

fig_comp.update_layout(
    xaxis_title="Année",
    yaxis_title="Prévalence moyenne (%)",
    title=f"Prévalence moyenne de {scenario} vs toutes les autres pathologies",
)

st.plotly_chart(fig_comp, use_container_width=True)

st.markdown(
    """
 Lecture : cette courbe compare la prévalence moyenne de la pathologie ciblée
à la prévalence moyenne de toutes les autres pathologies.  
On voit si la pathologie étudiée est en dessous, au niveau ou au-dessus
de la pression globale de morbidité.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 3️⃣ SUNBURST STRUCTURE SEXE → AGE
# ----------------------------------------------------
st.subheader("3️⃣ Structure des patients : pathologie → sexe → âge (Sunburst)")

annee_sun = st.selectbox(
    "Choisir une année pour analyser la structure détaillée",
    options=sorted(annees_selection),
)

df_sun = df_patho[df_patho["annee"] == annee_sun].copy()

df_sun_grp = (
    df_sun
    .groupby(["patho_niv1", "libelle_sexe", "libelle_classe_age"], as_index=False)["Ntop"]
    .sum()
)

fig_sun = px.sunburst(
    df_sun_grp,
    path=["patho_niv1", "libelle_sexe", "libelle_classe_age"],
    values="Ntop",
    color="libelle_sexe",
    title=f"Structure des patients {scenario} – {annee_sun}",
)

st.plotly_chart(fig_sun, use_container_width=True)

st.markdown(
    """
 Lecture : le sunburst montre comment se répartissent les patients de cette pathologie,
d'abord entre hommes et femmes, puis entre classes d'âge.  
Les segments les plus larges concentrent le plus de patients.
"""
)

st.markdown("---")

# ----------------------------------------------------
# 4️⃣ RADAR PAR CLASSE D'AGE
# ----------------------------------------------------
st.subheader("4️⃣ Profil par classe d'âge – Radar chart (Matplotlib)")

df_age = (
    df_patho[df_patho["annee"] == annee_sun]
    .groupby("libelle_classe_age", as_index=False)["Ntop"]
    .sum()
)

if df_age.empty:
    st.info("Pas de données pour cette année / pathologie.")
else:
    df_age["libelle_classe_age"] = pd.Categorical(
        df_age["libelle_classe_age"],
        categories=sorted(df["libelle_classe_age"].unique()),
        ordered=True,
    )
    df_age = df_age.sort_values("libelle_classe_age")

    labels = df_age["libelle_classe_age"].tolist()
    values = df_age["Ntop"].tolist()

    # fermer le cercle
    labels.append(labels[0])
    values.append(values[0])

    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False)

    fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    ax.plot(angles, values)
    ax.fill(angles, values, alpha=0.25)

    ax.set_thetagrids(
        angles * 180 / np.pi,
        labels,
        fontsize=8,
    )
    ax.set_title(
        f"Profil par classe d'âge – {scenario} ({annee_sun})",
        pad=20,
    )

    st.pyplot(fig)

st.markdown(
    """
 Lecture : ce radar met en avant les classes d'âge qui concentrent
le plus grand nombre de patients.  
Les pics du graphe indiquent les tranches d'âge à fort enjeu pour cette pathologie.
"""
)

# ----------------------------------------------------
# 5️⃣ APERÇU DES DONNÉES
# ----------------------------------------------------
with st.expander("🔍 Aperçu des données brutes utilisées pour ce focus"):
    st.dataframe(df_patho.head(300))
