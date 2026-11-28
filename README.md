# Monitoring & Decision-Support Dashboard — Réseau PME (INDIA, ENSAM Rabat)

**Person 3 deliverable:** a monitoring and decision-support dashboard that connects
real measurements (`mesures_brutes.csv`), the AI model's predictions
(`modele_final.pkl`) and the QoS optimization actions into one interface.

The full specification is in [`DASHBOARD_AGENT_BRIEF.md`](./DASHBOARD_AGENT_BRIEF.md).
This README is a stub; complete it during the build (setup, data contracts, screenshots).

## Status

Implemented end to end: ingestion → join → model (Random Forest + persistence baseline)
→ analysis (KPIs, alerts, before/after) → SQLite storage → Streamlit app.

- **Pages 1–3 and 6** use **real** data.
- **Pages 4 (Optimization)** and **5 (Before/After)** run on **synthetic** placeholders
  until Person 1 / Person 2 deliver; a banner marks them. Dropping real files into
  `data/raw/` and re-running the pipeline swaps them in and clears the banner.
- **Optional live Prometheus mode** (brief §11) is an off-by-default **stub** in
  `src/ingest/prometheus_client.py` — it depends on the team's exporter.

### Pages

1. Overview · 2. Predictions · 3. Alerts · 4. Optimization · 5. Before/After · 6. Data & Limitations

### Quickstart

```bash
uv venv --python 3.14 .venv && source .venv/bin/activate
uv pip install -r requirements.txt

python scripts/generate_placeholder_qos_data.py   # until Person 1/2 deliver
python scripts/run_pipeline.py
streamlit run app/main.py
pytest -q
```

## ⚠️ Do not modify teammate deliverables

**Rule: `group/` and `Livrables_IA/` hold other teammates' work. They are
READ-ONLY — never edit, move, rename, delete or overwrite anything in them.**

The dashboard consumes **copies**. Per brief section 3, the delivered files were
copied into the project; the originals stay exactly where their owners put them:

| Teammate source (read-only) | Copied to (dashboard) |
|---|---|
| `group/01. Methode1_collecte_clinique/campagne_reference/mesures_brutes.csv` | `data/raw/mesures_brutes.csv` |
| `group/99. AI_next_group/dataset_ia_clean.csv` | `data/raw/dataset_ia_clean.csv` |
| `group/01. Methode1_collecte_clinique/campagne_reference/resultats.md` | `data/reference/resultats.md` |
| `group/01. Methode1_collecte_clinique/campagne_reference/protocole.txt` | `data/reference/protocole.txt` |
| `Livrables_IA/modele/modele_final.pkl` | `models/modele_final.pkl` |
| `Livrables_IA/resultats/resultats generale.txt` | `models/resultats_generale.txt` |

The copies under `data/` and `models/` are themselves **read-only** (mode `444`)
so they cannot be edited by accident — they are verbatim mirrors of the
teammates' files and must stay that way.

To refresh a copy when a teammate publishes a new version, make it writable
first, then overwrite it:

```bash
chmod u+w data/raw/mesures_brutes.csv
cp "group/01. Methode1_collecte_clinique/campagne_reference/mesures_brutes.csv" data/raw/mesures_brutes.csv
chmod 444 data/raw/mesures_brutes.csv
```

Never edit the original under `group/` or `Livrables_IA/`.

## Repository layout

```
.
├── README.md
├── requirements.txt
├── config.yaml
├── app/                # Streamlit multipage app (layout only)
│   ├── main.py
│   └── pages/          # 1_Overview.py ... 6_Data_and_Limitations.py
├── src/                # all computation
│   ├── config.py
│   ├── schemas.py
│   ├── ingest/         # csv_loader.py, join.py, prometheus_client.py
│   ├── storage/        # database.py, repository.py
│   ├── model/          # loader.py, predict.py
│   ├── analysis/       # kpis.py, alerts.py, comparison.py
│   └── viz/            # charts.py
├── data/
│   ├── raw/            # delivered real files (brief section 3)
│   ├── reference/      # resultats.md, protocole.txt (test oracles)
│   ├── sample/         # synthetic placeholders (section 7.3)
│   └── processed/      # network.db, rejected_rows.csv
├── models/             # modele_final.pkl, resultats_generale.txt, model_card.json
├── scripts/            # run_pipeline.py, generate_placeholder_qos_data.py
└── tests/
```

## Setup

Requires **Python 3.14** (matches the team's environment; `scikit-learn==1.9.1`
has wheels for it). With `uv`:

```bash
uv venv --python 3.14 .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt

python scripts/generate_placeholder_qos_data.py   # until Person 1/2 deliver
python scripts/run_pipeline.py
streamlit run app/main.py
```

## Data contracts

- Real inputs and where to copy them: brief section 3.
- Real file schemas: brief section 4.
- Contracts for not-yet-delivered inputs: brief section 7.
- **Before/after (Person 2) — deviation from §7.2:** delivered as a flat table
  `timestamp, scenario, phase, throughput_mbps, latency_ms, packet_loss_pct, availability_pct, policy_id`
  instead of the brief's window-level raw columns. `src/ingest/csv_loader.py`
  normalizes it to the dashboard's canonical metric names (`throughput_mbps→debit_echo_mbps`,
  `latency_ms→rtt_moyen_ms`, `packet_loss_pct→perte_echo_pct`) and also accepts the
  brief's raw-column form. `qos OFF/ON` maps to `phase before/after`; scenarios must be
  `faible`/`moyen`/`fort`. `availability_pct` is treated as **derived** (brief §6.3).
- Files are read from `data/raw/` when present, otherwise from `data/sample/`
  (synthetic, `is_synthetic = true`). Dropping real files into `data/raw/` and
  re-running the pipeline replaces the synthetic data and clears the banner.

## Model

The dashboard uses the model delivered by Binome 3 and **never retrains or tunes it**
(brief sections 5.1, 5.3, 18).

- **Type:** scikit-learn `RandomForestRegressor` (`n_estimators=100`,
  `max_depth=None`, `min_samples_leaf=1`, `random_state=42`).
- **Target:** echo throughput of the **next window**, in Mbit/s
  (`cible_debit_echo_t_plus_1_mbps`) — not a percentage, not a saturation probability.
- **Inputs:** the 18 lag features listed in `src/schemas.py`; the loaded
  `model.feature_names_in_` is the source of truth and is checked against it.
- **Loaded from** `models/modele_final.pkl` via `src/model/loader.py` (cached), with a
  scikit-learn version check against the pin (`scikit-learn==1.9.1`).
- **Baseline:** the persistence rule ("next = last observed") is computed alongside it
  and shown next to the model on the Predictions page.

**Honest result:** the Random Forest does **not** beat the persistence baseline out of
sample. The dashboard states this prominently; training scores are in-sample.

| Partition | n | RF MAE | RF RMSE | Baseline MAE |
|---|---:|---:|---:|---:|
| entrainement | 84 | 0.308 | 0.420 | 0.569 |
| validation | 21 | 0.645 | 0.848 | 0.290 |
| test | 21 | 0.809 | 1.120 | 0.468 |
