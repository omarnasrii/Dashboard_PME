# Monitoring and decision-support dashboard: PME network (INDIA, ENSAM Rabat)

**Person 3 deliverable.** This dashboard connects three items:

- the real measurements (`mesures_brutes.csv`),
- the predictions of the AI model (`modele_final.pkl`),
- the QoS optimization actions.

The full specification is in [`DASHBOARD_AGENT_BRIEF.md`](./DASHBOARD_AGENT_BRIEF.md).

## Status

The pipeline is complete. It does these steps:

1. Ingest the two real files.
2. Join the ML samples to the raw windows.
3. Load the model and score every sample.
4. Compute the analysis (KPIs, alerts, before/after).
5. Store the results in SQLite.

The Streamlit app shows the results.

- **Pages 1, 2, 3, and 6** use **real** data.
- **Page 4 (Optimization)** and **Page 5 (Before/After)** use **synthetic** placeholders. Person 1 and Person 2 must deliver the real files. A banner marks the synthetic data. Copy the real files into `data/raw/`. Then run the pipeline again. The pipeline swaps the data and clears the banner.
- **Optional live Prometheus mode** (brief section 11) is an off-by-default **stub** in `src/ingest/prometheus_client.py`. It needs the team exporter.

### Pages

1. Overview. 2. Predictions. 3. Alerts. 4. Optimization. 5. Before/After. 6. Data and limitations.

### Quickstart

```bash
uv venv --python 3.14 .venv && source .venv/bin/activate
uv pip install -r requirements-dev.txt
uv pip install -e .                # makes the `src` package importable

python scripts/generate_placeholder_qos_data.py   # until Person 1/2 deliver
python scripts/run_pipeline.py
streamlit run app/main.py
pytest -q
ruff check .
```

**Note.** If `data/raw/` has no Person 1 or Person 2 files, run `python scripts/generate_placeholder_qos_data.py` first. This step writes synthetic files to `data/sample/`. If you skip this step, the pipeline still runs. Pages 4 and 5 show a "no data" message.

## Repository layout

```
.
├── README.md
├── LICENSE
├── pyproject.toml      # package metadata, ruff and pytest config
├── requirements.txt
├── requirements-dev.txt
├── requirements.lock.txt
├── config.yaml
├── .github/workflows/  # ci.yml: lint and test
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

You must use **Python 3.14**. This version matches the team environment. The package `scikit-learn==1.9.1` has wheels for it. Use `uv`:

```bash
uv venv --python 3.14 .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
uv pip install -r requirements-dev.txt   # runtime dependencies plus the dev tools
uv pip install -e .                      # install this project in editable mode

python scripts/generate_placeholder_qos_data.py   # until Person 1/2 deliver
python scripts/run_pipeline.py
streamlit run app/main.py
```

The editable install (`-e .`) puts the `src` package on the path. It removes the need for `sys.path` changes in the pages and the scripts. Run it once per environment.

For a runtime-only environment, install `requirements.txt`.
For the exact versions of the validated environment, install `requirements.lock.txt`.

## Data contracts

- The real inputs and their location: brief section 3.
- The real file schemas: brief section 4.
- The contracts for the not-yet-delivered inputs: brief section 7.
- **Before/after (Person 2). Deviation from section 7.2.** Person 2 delivers a flat table with these columns:
  `timestamp, scenario, phase, throughput_mbps, latency_ms, packet_loss_pct, availability_pct, policy_id`.
  The module `src/ingest/csv_loader.py` normalizes this table to the dashboard metric names (`throughput_mbps` to `debit_echo_mbps`, `latency_ms` to `rtt_moyen_ms`, `packet_loss_pct` to `perte_echo_pct`). The loader also accepts the raw-column form of the brief. The loader maps `qos OFF/ON` to `phase before/after`. The scenario must be `faible`, `moyen`, or `fort`. The dashboard treats `availability_pct` as **derived** (brief section 6.3).
- The pipeline reads `data/raw/` when the files are present. It reads `data/sample/` when they are absent. The sample data is synthetic and has `is_synthetic = true`. If you copy real files into `data/raw/` and run the pipeline again, the pipeline replaces the synthetic data and clears the banner.

## Model

The dashboard uses the model from Binome 3. It **never retrains or tunes** the model (brief sections 5.1, 5.3, 18).

- **Type:** scikit-learn `RandomForestRegressor` with `n_estimators=100`, `max_depth=None`, `min_samples_leaf=1`, and `random_state=42`.
- **Target:** the echo throughput of the **next window**, in Mbit/s (`cible_debit_echo_t_plus_1_mbps`). It is not a percentage and not a saturation probability.
- **Inputs:** the 18 lag features in `src/schemas.py`. The attribute `model.feature_names_in_` is the source of truth. The loader checks the feature frame against it.
- **Source:** `models/modele_final.pkl`, loaded by `src/model/loader.py` (cached). The loader compares the scikit-learn version of the pickle with the pin (`scikit-learn==1.9.1`).
- **Baseline:** the persistence rule ("next = last observed"). The dashboard computes it together with the model. The Predictions page shows both.

**Important result:** the Random Forest **does not beat** the persistence baseline out of sample. The dashboard shows this clearly. The training scores are in-sample.

| Partition | n | RF MAE | RF RMSE | Baseline MAE |
|---|---:|---:|---:|---:|
| entrainement | 84 | 0.308 | 0.420 | 0.569 |
| validation | 21 | 0.645 | 0.848 | 0.290 |
| test | 21 | 0.809 | 1.120 | 0.468 |

## Development

- Lint: `ruff check .`. The rules are in `pyproject.toml`.
- Test: `pytest -q`.
- CI: `.github/workflows/ci.yml` runs `ruff check .` and `pytest -q` on every push and pull request.

## Security

The app loads the model with `joblib`. Unpickling runs the code in the file. Load the model from the team only. Do not unpickle a file from an untrusted source.

`model_card.json` records the SHA-256 of `modele_final.pkl`. The loader compares the file with this value. On a mismatch, the app shows a warning in the sidebar. It does not block the load. Update the `sha256` value in `model_card.json` if Binome 3 replaces the pickle.

## License

MIT. See [LICENSE](./LICENSE).
