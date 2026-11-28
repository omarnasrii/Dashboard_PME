"""Page 6 : Données & limites. Mise en page uniquement."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from src import ui

ui.page_header("Données & limites")

conn, cfg = ui.get_context()
ui.sidebar(conn, cfg, show_partition=False)

st.subheader("Dispositif de mesure")
st.markdown(
    """
- Banc d'essai **UDP local sur une seule machine** (client et serveur sur `127.0.0.1`), pas du
  trafic Packet Tracer en direct et pas le réseau de la clinique.
- Plafond de réponse du serveur : 4 Mbit/s, file d'attente de 32 paquets, paquets de 1 200 octets.
- Campagne : 6 sessions × 24 fenêtres = 144 fenêtres, environ 3 minutes au total (2026-11-07, 14:18 à 14:21 UTC).
- Un seul flux (hospitalisation vers serveur clinique). Aucune dimension VLAN, service ou par appareil.
- Trois scénarios : `faible`, `moyen`, `fort` (blocs de 4 fenêtres, répétés deux fois par session).
"""
)

st.divider()
st.subheader("Modèle")
st.markdown(
    """
- RandomForestRegressor de scikit-learn (`n_estimators=100`, `max_depth=None`,
  `min_samples_leaf=1`, `random_state=42`), sauvegardé avec scikit-learn 1.9.1.
- Cible : débit écho de la fenêtre suivante (Mbit/s).
- La forêt aléatoire est en retrait par rapport à la référence de persistance en validation et en test (voir Prédictions).
"""
)

st.divider()
st.subheader("Limites")
st.markdown(
    """
1. Les données viennent d'une simulation locale sur une seule machine, pas du réseau de la clinique ni de trafic Packet Tracer en direct.
2. Échantillon réduit : 144 fenêtres (environ 3 minutes) ; le modèle a appris sur 84 exemples ; le test est une seule session de 21 fenêtres.
3. La forêt aléatoire est en retrait par rapport à la référence de persistance hors échantillon.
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
