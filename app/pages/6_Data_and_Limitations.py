"""Page 6 : Données & limites. Mise en page uniquement."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import ui
from src.analysis import kpis
from src.model import predict

ui.page_header("Données & limites")

conn, cfg = ui.get_context()
ui.sidebar(conn, cfg, show_partition=False)

cap = cfg["network"]["link_capacity_mbps"]
queue = cfg["network"]["queue_packets"]

raw = ui.read_table(conn, "raw_windows")
ml = ui.read_table(conn, "ml_samples")
facts = kpis.dataset_facts(raw, ml)

fenetres = facts.get("fenetres", "?")
sessions = facts.get("sessions", "?")
par_session = facts.get("fenetres_par_session", "?")
scenarios = facts.get("scenarios", "?")
entrainement = facts.get("entrainement", "?")
test = facts.get("test", "?")

# Span of the campaign, read from the stored timestamps.
if raw.empty:
    duree, periode = "?", "?"
else:
    t = pd.to_datetime(raw["debut_utc"], utc=True)
    duree = f"{(t.max() - t.min()).total_seconds() / 60:.0f}"
    periode = f"{t.min().strftime('%Y-%m-%d, %H:%M')} à {t.max().strftime('%H:%M')} UTC"

if ml.empty:
    model_conclusion = "Scores indisponibles : aucune prédiction chargée."
    limitation_conclusion = "Le résultat du modèle n'est pas disponible : aucune prédiction chargée."
elif predict.rf_trails_baseline(ml):
    model_conclusion = (
        "La forêt aléatoire est en retrait par rapport à la référence de persistance "
        "en validation et en test (voir Prédictions)."
    )
    limitation_conclusion = (
        "La forêt aléatoire est en retrait par rapport à la référence de persistance hors échantillon."
    )
else:
    model_conclusion = (
        "La forêt aléatoire égale ou dépasse la référence de persistance hors échantillon "
        "(voir Prédictions)."
    )
    limitation_conclusion = "La forêt aléatoire égale ou dépasse la référence de persistance hors échantillon."

st.subheader("Dispositif de mesure")
st.markdown(
    f"""
- Banc d'essai **UDP local sur une seule machine** (client et serveur sur `127.0.0.1`), pas du
  trafic Packet Tracer en direct et pas le réseau de la clinique.
- Plafond de réponse du serveur : {cap:g} Mbit/s, file d'attente de {queue} paquets, paquets de 1 200 octets.
- Campagne : {sessions} sessions × {par_session} fenêtres = {fenetres} fenêtres, environ {duree} minutes au total ({periode}).
- Un seul flux (hospitalisation vers serveur clinique). Aucune dimension VLAN, service ou par appareil.
- {scenarios} scénarios : `faible`, `moyen`, `fort` (blocs de 4 fenêtres, répétés deux fois par session).
"""
)

st.divider()
st.subheader("Modèle")
st.markdown(
    f"""
- RandomForestRegressor de scikit-learn (`n_estimators=100`, `max_depth=None`,
  `min_samples_leaf=1`, `random_state=42`), sauvegardé avec scikit-learn 1.9.1.
- Cible : débit écho de la fenêtre suivante (Mbit/s).
- {model_conclusion}
"""
)

st.divider()
st.subheader("Limites")
st.markdown(
    f"""
1. Les données viennent d'une simulation locale sur une seule machine, pas du réseau de la clinique ni de trafic Packet Tracer en direct.
2. Échantillon réduit : {fenetres} fenêtres (environ {duree} minutes) ; le modèle a appris sur {entrainement} exemples ; le test est une seule session de {test} fenêtres.
3. {limitation_conclusion}
4. Les blocs de scénario sont courts et réguliers (4 fenêtres), donc les résultats peuvent ne pas se généraliser.
5. La disponibilité est dérivée, pas mesurée.
6. Les seuils d'alerte sont des heuristiques dérivées de trois types de scénario.
7. Les pages Optimisation et Avant / Après affichent des données synthétiques tant que les coéquipiers n'ont pas livré.
"""
)

st.divider()
st.subheader("Origine des données")
lineage = pd.DataFrame(
    [
        ("data/raw/mesures_brutes.csv", "Vue d'ensemble, Alertes, Prédictions", "Binôme 2"),
        ("data/raw/dataset_ia_clean.csv", "Prédictions", "Binôme 2, Binôme 3"),
        ("models/modele_final.pkl", "Prédictions", "Binôme 3"),
        ("data/raw/optimization_actions.csv", "Optimisation", "Personne 1 (membre 7)"),
        ("data/raw/measurements_qos.csv", "Avant / Après", "Personne 2 (membre 8)"),
    ],
    columns=["Fichier", "Pages", "Propriétaire"],
)
st.dataframe(lineage, width="stretch", hide_index=True)
