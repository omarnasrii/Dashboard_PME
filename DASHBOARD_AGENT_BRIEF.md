# Agent Brief: Monitoring & Decision-Support Dashboard (v2, based on the real delivered files)

## 1. Context

Student project (ENSAM Rabat, filière INDIA): **"Conception et optimisation intelligente d'un réseau local pour une PME"**, inspired by a clinic in Rabat. The dashboard you build is the **Person 3** deliverable: it connects measurements, the AI model's predictions, and optimization actions into one monitoring and decision-support interface.

You do **not** train or tune models, design QoS policies, or run network tests. Other team members own those. Treat their outputs as inputs.

### 1.1 What is already delivered (real data, use it now)

| Source | Owner | Status |
|---|---|---|
| Raw measurements (`mesures_brutes.csv`) | Binome 2 (Zaid Nouali, Mohamed Bouaddi) | **Delivered** |
| ML dataset (`dataset_ia_clean.csv`) | Binome 2 → Binome 3 | **Delivered** |
| Trained model (`modele_final.pkl`) + results text | Binome 3 (Ihsan Askour, Malak Bekbichi) | **Delivered** |

### 1.2 What is NOT delivered yet (use clearly labeled synthetic placeholders)

| Source | Owner | Status |
|---|---|---|
| QoS optimization actions log | Person 1 (Trinome 1, "member 7") | **Not delivered** |
| Before/after QoS measurements and comparison | Person 2 (Trinome 1, "member 8") | **Not delivered** |

Pages 1 and 2 must work on real data from day one. Pages 4 and 5 depend on the undelivered files, so build them against the contracts in section 7 using synthetic data, and **label that data as synthetic in the UI** (see 7.3).

## 2. Real measurement setup (read this, it shapes every design choice)

From `protocole.txt` and the Lot 2 README:

- The measurements come from a **local UDP test bench on one machine** (client and server on `127.0.0.1`), **not from live Packet Tracer traffic**. Packet Tracer was only used to verify topology and addressing.
- The flow represents *hospitalisation → clinic server*. There is **one flow**. There are **no VLAN, service, or per-device columns** in the real data.
- The server applies a **response cap of 4 Mbit/s** with a **queue of 32 packets**. Packets are 1,200 bytes. When the queue is full, new packets are dropped.
- Campaign: **6 sessions × 24 windows = 144 windows**. Each window emits for 1 s. Consecutive windows start about **1.3 s apart**. Raw timestamps span roughly 3 minutes (2026-11-07, 14:18 to 14:21 UTC).
- Three load scenarios, each lasting 4 consecutive windows, repeated twice per session:

| Scenario | Meaning | Offered (Mbit/s) | Echo (Mbit/s) | RTT mean (ms) | Loss (%) |
|---|---|---|---|---|---|
| `faible` | low load | 0.80 to 1.07 | 0.80 to 1.07 | 0.30 to 0.75 | 0 |
| `moyen` | medium load | 2.59 to 3.23 | 2.59 to 3.23 | 0.30 to 0.97 | 0 |
| `fort` | overload, link saturated | 5.11 to 6.32 | 3.78 to 4.32 | 67 to 79 | 21.6 to 32.3 |

**Consequences for the dashboard:**
- Use the scenario names `faible`, `moyen`, `fort`. Do not invent `normal/congested/critical`.
- Drop per-VLAN views. The only dimensions are **session (`run_id`), scenario, and time**.
- "Throughput" means `debit_echo_mbps`. "Latency" means `rtt_moyen_ms` (and `rtt_p95_ms`). "Packet loss" means `perte_echo_pct`.
- **Availability is not measured.** Derive it (see 6.3) and label it as derived.
- Show the 4 Mbit/s cap everywhere throughput is plotted (a horizontal reference line).
- A permanent "Data & Limitations" page must state that the data comes from a single-machine simulation (see section 10).

## 3. Input files and where to put them

Copy the delivered files into the project like this:

| Source file (in the team's zips) | Copy to |
|---|---|
| `group/01. Methode1_collecte_clinique/campagne_reference/mesures_brutes.csv` | `data/raw/mesures_brutes.csv` |
| `group/99. AI_next_group/dataset_ia_clean.csv` | `data/raw/dataset_ia_clean.csv` |
| `group/01. Methode1_collecte_clinique/campagne_reference/resultats.md` | `data/reference/resultats.md` (reference numbers for tests) |
| `group/01. Methode1_collecte_clinique/campagne_reference/protocole.txt` | `data/reference/protocole.txt` |
| `Livrables_IA/modele/modele_final.pkl` | `models/modele_final.pkl` |
| `Livrables_IA/resultats/resultats generale.txt` | `models/resultats_generale.txt` |

**Do not use** these (they exist in the zips but are out of scope):
- `group/03. Methode2_Datasets_packettracer/`: a different Packet Tracer experiment predicting *link unavailability* with other features. It does not match the delivered model. Never mix it with the throughput model.
- `group/02…`, `04…`, `05…`: Packet Tracer scripts, Grafana/Prometheus import pack, and report exports.
- `Livrables_IA/donnees/*_ML.csv`: the same 126 rows as `dataset_ia_clean.csv`, but without `run_id`/`fenetre`, so they cannot be joined to timestamps.

## 4. Real file schemas

### 4.1 `mesures_brutes.csv` (comma-separated, CRLF line endings, 144 rows)

```
run_id, fenetre, debut_utc, scenario, duree_s, debit_cible_mbps, flux_udp,
paquets_envoyes, echos_recus, debit_offert_mbps, debit_echo_mbps,
rtt_moyen_ms, rtt_p95_ms, perte_echo_pct, cpu_client_pct_un_coeur, serveur
```

- `run_id`: 32-char hex id of the session (6 distinct values).
- `fenetre`: window index within the session, 0 to 23.
- `debut_utc`: ISO 8601 with timezone, e.g. `2026-11-07T14:18:39.014421+00:00`.
- `scenario`: `faible`, `moyen` or `fort`.

### 4.2 `dataset_ia_clean.csv` (comma-separated, CRLF, 126 rows, 22 columns)

```
run_id, fenetre, partition,
<18 model features>,
cible_debit_echo_t_plus_1_mbps
```

- `partition`: `entrainement` (84 rows), `validation` (21), `test` (21). **Partitions are whole sessions**: 4 sessions train, 1 validation, 1 test. There is no row-level shuffling.
- `fenetre` here is the window **t** (starts at 2 because two lags are needed, ends at 22 because the target needs window t+1). That gives 21 rows per session.
- **There is no timestamp and no scenario column.** Obtain them by joining to `mesures_brutes.csv` (see 5.2).

### 4.3 The 18 model features (exact names and order)

```
debit_offert_mbps, debit_offert_mbps_moins_1, debit_offert_mbps_moins_2,
debit_echo_mbps,   debit_echo_mbps_moins_1,   debit_echo_mbps_moins_2,
rtt_moyen_ms,      rtt_moyen_ms_moins_1,      rtt_moyen_ms_moins_2,
rtt_p95_ms,        rtt_p95_ms_moins_1,        rtt_p95_ms_moins_2,
perte_echo_pct,    perte_echo_pct_moins_1,    perte_echo_pct_moins_2,
flux_udp,          flux_udp_moins_1,          flux_udp_moins_2
```

`_moins_1` / `_moins_2` mean the value 1 and 2 windows before t. The loaded model exposes this list as `model.feature_names_in_`; use that as the source of truth and assert that your feature frame has exactly these columns in this order.

## 5. Model integration

### 5.1 The model

- File: `modele_final.pkl`, loaded with `joblib.load`.
- Type: scikit-learn **`RandomForestRegressor`** (`n_estimators=100`, `max_depth=None`, `min_samples_leaf=1`, `random_state=42`).
- **Saved with scikit-learn 1.9.1** (stored in the pickle). Pin `scikit-learn==1.9.1` in `requirements.txt`. If installation fails on the user's Python version, report it. Do not loosen the pin silently. If the installed version differs from the pickle's version, show a warning in the UI.
- **Target:** the **echo throughput of the next window, in Mbit/s** (`cible_debit_echo_t_plus_1_mbps`). It is *not* a percentage and *not* a saturation probability.
- Binome 3 delivered **no `model_card.json`**. Create `models/model_card.json` yourself from the facts in this section and `resultats_generale.txt`, and mark it `"authored_by": "Person 3, from Binome 3's results file"`.
- Only load pickles from the team's own files. Do not unpickle anything uploaded by an end user.

### 5.2 Join logic (needed for timestamps and scenarios)

For a row of `dataset_ia_clean.csv` with `(run_id, fenetre = t)`:
- **Features' window** = raw row `(run_id, fenetre = t)` → gives `debut_utc` and `scenario` of the **current** window.
- **Target window** = raw row `(run_id, fenetre = t+1)` → gives `target_debut_utc` and `target_scenario`. Plot predictions at the **target** window's time, since that is the moment being predicted.
- Assert zero unmatched rows (all 126 must match for both joins).

### 5.3 Published performance (from `resultats generale.txt` and `resultats.md`)

| Partition | Random Forest MAE (Mbit/s) | Persistence baseline MAE ("next = last observed") |
|---|---|---|
| Training (84) | 0.308 *(in-sample, computed on the same data it learned from)* | 0.569 |
| Validation (21) | **0.645** (RMSE 0.848) | **0.290** |
| Test (21) | **0.809** (RMSE 1.120) | **0.468** |

For reference, the model team's Linear Regression scored MAE 0.739 / RMSE 1.036 on validation.

**The delivered Random Forest does not beat the trivial persistence baseline on validation or test.** This is a real result, not a bug. The dashboard must show it honestly and prominently on the Predictions page, with the baseline as a second line next to the model. Do not hide it, tune it away, or retrain. Mark the training partition clearly as "in-sample".

### 5.4 Prediction module (`src/model/`)

- `loader.py`: load the pickle once (cached), compare its sklearn version with the installed one, expose `feature_names_in_`.
- `predict.py`: given a DataFrame with the 18 columns, return predictions. Reject frames with missing or reordered columns with a clear error.
- Also compute the **persistence baseline** (`debit_echo_mbps` of window t as the prediction for t+1) so both can be plotted and scored.
- Precompute predictions for all 126 rows during the pipeline run and store them. The dashboard reads them from the database.

## 6. Derived metrics and thresholds

All constants live in `config.yaml`. Never hard-code them.

### 6.1 Link capacity

`link_capacity_mbps: 4.0` (from `protocole.txt`). Utilization = `debit_echo_mbps / 4.0 × 100`. Note that echo throughput saturates near the cap (observed maximum 4.32 Mbit/s), so utilization slightly above 100% can occur in `fort`.

### 6.2 Alert thresholds (initial values, derived from the observed scenario ranges; the user can edit them)

| Metric | Warning | Critical | Why |
|---|---|---|---|
| Utilization (actual or **predicted** echo throughput) | ≥ 75% | ≥ 90% | `moyen` peaks near 81%, `fort` is always ≥ 94% |
| RTT mean (ms) | ≥ 5 | ≥ 30 | `faible`/`moyen` stay under 1 ms mean; `fort` is 67 to 79 ms |
| Packet loss (%) | ≥ 1 | ≥ 10 | `faible`/`moyen` have 0%; `fort` has 22 to 32% |

Show these rules and the reasoning on the Alerts page. State that they are heuristics derived from three scenario types, not validated service-level targets.

### 6.3 Availability (derived, not measured)

`availability_pct` = share of windows where `perte_echo_pct < availability_loss_max_pct`. Default `availability_loss_max_pct: 50`, reusing the 0.5 unavailability threshold the group used in its Packet Tracer dataset. Label this metric **"derived availability"** with a tooltip explaining the definition. On the real data it will be 100%, because the highest observed loss is about 32%. That is expected.

## 7. Contracts for the not-yet-delivered inputs

Build and test these against synthetic data. Validate real files against the same contracts when they arrive. If the real files differ, adapt `src/schemas.py` only and note the deviation in the README.

### 7.1 `optimization_actions.csv` (Person 1, Trinome member 7)

| Column | Type | Description |
|---|---|---|
| `timestamp` | ISO 8601 datetime | When the action was decided |
| `condition` | string | Condition label from the decision engine (labels to be confirmed with Person 1) |
| `predicted_echo_mbps` | float, optional | Prediction that triggered it |
| `policy_id` | string | QoS policy applied |
| `qos_class` | string | e.g. `EF`, `AF31`, `BE`, `scavenger` |
| `bandwidth_limit_pct` | float | Limit applied to low-priority traffic |
| `applied` | bool | Whether it was applied in the test |
| `reason` | string | Short explanation |

### 7.2 Before/after QoS data (Person 2, Trinome member 8)

Preferred form: **window-level file** `measurements_qos.csv` with the same columns as `mesures_brutes.csv` plus:
- `phase`: `before` (no QoS) or `after` (with QoS)
- `policy_id`: optional

Optional: `comparison_summary.csv` from Person 2 with columns `scenario, metric, before_mean, after_mean, improvement_pct, p_value`. **If it exists, display Person 2's numbers and significance. Do not recompute your own p-values.** If it does not exist, compute only means and relative changes from the window-level file and label them "indicative, no significance test".

Scenarios must use `faible`, `moyen`, `fort`. Confirm this with Person 2.

### 7.3 Synthetic placeholder data

`scripts/generate_placeholder_qos_data.py` creates fake `optimization_actions.csv` and `measurements_qos.csv` in `data/sample/`, with a fixed random seed, the real column contracts above, and "after" metrics modestly better than "before" in `moyen`/`fort`. Every row loaded from it gets `is_synthetic = true` in the database. **Any page showing synthetic rows must display a persistent banner: "SYNTHETIC DEMO DATA, not measured. Replace with Person 1/Person 2 deliverables."** The banner disappears only when the data comes from real files placed in `data/raw/`.

## 8. Storage

SQLite file at `data/processed/network.db` (standard library `sqlite3` or SQLAlchemy). Tables:

| Table | Content |
|---|---|
| `raw_windows` | `mesures_brutes.csv` (144 rows) |
| `ml_samples` | `dataset_ia_clean.csv` joined to timestamps/scenarios, plus `rf_prediction`, `baseline_prediction`, `target_actual` |
| `optimization_actions` | section 7.1, with `is_synthetic` |
| `qos_measurements` | section 7.2 window-level, with `is_synthetic` |
| `comparison_summary` | Person 2's summary if provided |
| `ingest_log` | file, rows loaded, rows rejected, timestamp |

Requirements: idempotent ingestion (running twice never duplicates rows; unique key `(run_id, fenetre)` for real windows), rejected rows written to `data/processed/rejected_rows.csv` with a reason, and a printed summary per run.

Validation rules for real files: required columns present; `scenario` in {`faible`,`moyen`,`fort`}; loss 0 to 100; throughput, RTT and counts non-negative; `debut_utc` parseable; no duplicate `(run_id, fenetre)`.

## 9. Dashboard pages (Streamlit + Plotly)

Streamlit multipage app. Page files contain layout only. All computation lives in `src/`. Sidebar on every page: session selector (`run_id`, shown as "Session 1 to 6" in time order), scenario filter, partition filter where relevant, and a data-status box (rows per table, last pipeline run, model type and sklearn version, synthetic-data warning).

**1. Overview (real data)**
- KPI cards for the selection: echo throughput, offered throughput, RTT mean and p95, packet loss, utilization %, derived availability.
- Time-series of offered vs echo throughput with the **4 Mbit/s cap line** and shaded bands per scenario. Second chart for RTT (log scale option) and loss.
- Scenario summary table (medians). **It must reproduce `resultats.md`**: `faible` offered 1.003 / echo 1.003 / RTT 0.457 / loss 0.000; `moyen` 2.952 / 2.952 / 0.502 / 0.000; `fort` 5.832 / 4.291 / 70.433 / 27.285.

**2. Predictions (real data)**
- Actual next-window echo throughput vs **Random Forest prediction** vs **persistence baseline**, per session.
- MAE and RMSE for RF and baseline by partition, matching section 5.3 (RF test MAE 0.809, validation 0.645; baseline test 0.468, validation 0.290).
- A plain-language callout stating that the RF does not currently beat the baseline out of sample, and that training-partition scores are in-sample.
- Residual chart. Markers for windows whose **predicted** utilization crosses the alert thresholds.
- Caveat text: the model predicts echo throughput, which is capped by the link. It can flag saturation (predicted near 4 Mbit/s) but cannot say how far offered load exceeds capacity.

**3. Alerts (real data)**
- Rule-based alerts (section 6.2) on actual metrics and on predicted utilization. Table: timestamp, session, scenario, metric, value, threshold, level. Severity counts. Rule explanations read from `config.yaml`.
- Mark whether each alert came from an **actual** reading or a **prediction**.

**4. Optimization (synthetic until Person 1 delivers)**
- Timeline of QoS actions, counts per condition and policy, and the link between each action and the alert/prediction at that time. Synthetic banner applies.

**5. Before / After (synthetic until Person 2 delivers)**
- Per scenario and metric: before vs after bars, `improvement_pct`, and Person 2's `p_value` marker (`< 0.05`) when provided. Headline sentences generated from data, e.g. "RTT in `fort`: 70.4 ms → X ms (−Y%)". Never hard-code result text. Synthetic banner applies.

**6. Data & Limitations**
- The facts of section 2 (single-machine UDP bench, 4 Mbit/s cap, 6 sessions, about 3 minutes of data, one flow), the model facts of section 5, and the limitations of section 10. A short data-lineage table (which file feeds which page and who owns it).

## 10. Limitations the UI must state (do not omit)

1. Data comes from a **local simulation on one machine**, not from the clinic's LAN or live Packet Tracer traffic.
2. **Small sample:** 144 windows, about 3 minutes total; the model trained on 84 samples. Test partition is a single 21-window session.
3. The Random Forest **does not beat the persistence baseline** on validation and test.
4. Scenario blocks are short and regular (4 windows each), so results may not generalize to real traffic.
5. Availability is derived, not measured.
6. Alert thresholds are heuristics from three scenarios.
7. Before/after and optimization pages show synthetic data until the teammates deliver.

## 11. Optional: live Prometheus mode

Only build this **after** everything else works. Off by default (`prometheus.enabled: false`).

The team's exporter `supervision.py` serves `/metrics` on `127.0.0.1:9108` and exposes **only the last window**. Prometheus scrapes every 1 s (`prometheus.yml`) and, per the README, listens on `127.0.0.1:9091`. Metric names (units differ from the CSV, convert on ingest):

| Prometheus metric | CSV column | Conversion |
|---|---|---|
| `clinique_offered_megabits_per_second` | `debit_offert_mbps` | none |
| `clinique_echo_megabits_per_second` | `debit_echo_mbps` | none |
| `clinique_rtt_mean_seconds` | `rtt_moyen_ms` | × 1000 |
| `clinique_rtt_p95_seconds` | `rtt_p95_ms` | × 1000 |
| `clinique_echo_loss_ratio` | `perte_echo_pct` | × 100 |
| `clinique_udp_flows` | `flux_udp` | none |
| `clinique_last_window_age_seconds` | n/a | freshness indicator |

Caveats to handle: a 1 s scrape of windows that start about 1.3 s apart yields repeated values, so de-duplicate by detecting value changes. A live prediction needs three consecutive distinct windows to build the lag features. If Prometheus is unreachable, fall back to the database and show a warning. The rest of the app must not know which source supplied the data.

## 12. Technology

Python, `pandas`, `numpy`, `scikit-learn==1.9.1`, `joblib`, `streamlit`, `plotly`, `pyyaml`, `pytest`, optional `requests` for Prometheus. Pin versions in `requirements.txt`. Use a Python version that scikit-learn 1.9.1 supports.

## 13. Repository structure

```
dashboard-project/
├── README.md
├── requirements.txt
├── config.yaml
├── app/
│   ├── main.py
│   └── pages/
│       ├── 1_Overview.py
│       ├── 2_Predictions.py
│       ├── 3_Alerts.py
│       ├── 4_Optimization.py
│       ├── 5_Before_After.py
│       └── 6_Data_and_Limitations.py
├── src/
│   ├── config.py
│   ├── schemas.py                # real schemas (section 4) and contracts (section 7)
│   ├── ingest/ (csv_loader.py, join.py, prometheus_client.py)
│   ├── storage/ (database.py, repository.py)
│   ├── model/ (loader.py, predict.py)
│   ├── analysis/ (kpis.py, alerts.py, comparison.py)
│   └── viz/charts.py
├── data/
│   ├── raw/          # the delivered real files (section 3)
│   ├── reference/    # resultats.md, protocole.txt (test oracles)
│   ├── sample/       # synthetic placeholders (section 7.3)
│   └── processed/    # database, rejected rows
├── models/           # modele_final.pkl, resultats_generale.txt, model_card.json
├── scripts/
│   ├── run_pipeline.py
│   └── generate_placeholder_qos_data.py
└── tests/
```

## 14. `config.yaml` (starting values)

```yaml
data:
  raw_dir: data/raw
  processed_dir: data/processed
  database: data/processed/network.db
model:
  path: models/modele_final.pkl
  card: models/model_card.json
network:
  link_capacity_mbps: 4.0
  queue_packets: 32
  availability_loss_max_pct: 50
alerts:
  utilization_pct:   {warning: 75, critical: 90}
  rtt_mean_ms:       {warning: 5,  critical: 30}
  packet_loss_pct:   {warning: 1,  critical: 10}
prometheus:
  enabled: false
  url: http://127.0.0.1:9091
dashboard:
  refresh_seconds: 30
  language: en
```

## 15. Tests (use the real numbers as oracles)

- **Ingestion:** `mesures_brutes.csv` loads 144 rows, 6 distinct `run_id`, 3 scenarios × 48 windows; `dataset_ia_clean.csv` loads 126 rows split 84/21/21; both joins match all 126 rows; running the pipeline twice gives identical row counts.
- **Schema validation:** missing column fails; loss outside 0 to 100 is rejected; unknown scenario is rejected; duplicate `(run_id, fenetre)` is rejected.
- **Scenario table:** medians match `resultats.md` (section 9, page 1) to 3 decimals.
- **Model:** the loaded model has 18 features and `feature_names_in_` equals the list in 4.3; RF MAE is about 0.645 on validation and 0.809 on test (tolerance 0.002); persistence baseline MAE is about 0.290 on validation and 0.468 on test; training RF MAE is about 0.308.
- **Alerts:** boundary values (exactly at warning, exactly at critical) classify correctly; changing `config.yaml` changes the alerts.
- **Comparison:** `improvement_pct` has the correct sign for "lower is better" metrics (RTT, loss) and "higher is better" metrics (throughput).
- **Synthetic flag:** rows from `data/sample/` always carry `is_synthetic = true` and trigger the banner.

## 16. Build order

1. Scaffold the repo, `requirements.txt`, `config.yaml`, README stub.
2. `schemas.py` and the loaders; ingest the two real CSVs with validation and tests.
3. Implement the join (5.2) and store `ml_samples`.
4. Model loader and predictor, baseline, `model_card.json`; verify the numbers in section 5.3 before building any UI.
5. KPI, alert and comparison functions with tests.
6. Placeholder generator for Person 1/Person 2 data, with the synthetic flag.
7. Sidebar and main app, then pages 1 and 2 (real data), then 3, then 4 and 5 (synthetic), then 6.
8. Optional Prometheus mode (section 11).
9. Full test run, manual check of every page, README with setup, data contracts, and screenshots.

## 17. Run instructions (for the README)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/generate_placeholder_qos_data.py   # until Person 1/2 deliver
python scripts/run_pipeline.py
streamlit run app/main.py
```

## 18. Acceptance criteria

- [ ] Runs end to end from the delivered real files plus synthetic placeholders.
- [ ] Pages 1 to 3 and 6 use only real data. Pages 4 and 5 show the synthetic banner until real files exist.
- [ ] Scenario medians match `resultats.md`. Model scores match section 5.3.
- [ ] The Predictions page shows the RF **and** the persistence baseline, and states that the RF does not beat it out of sample.
- [ ] The model is loaded from `models/`, never retrained, and the UI shows its type and sklearn version.
- [ ] Dropping Person 1/Person 2 files into `data/raw/` and re-running the pipeline replaces the synthetic data and removes the banner.
- [ ] Missing files, empty tables, or a missing model produce a UI message, not a traceback.
- [ ] `pytest -q` passes.

## 19. Open questions (ask the team, do not guess silently)

1. **Person 1 (member 7):** condition labels, policy IDs and QoS classes used by the decision engine; will actions be logged with timestamps and the predicted value?
2. **Person 2 (member 8):** will before/after data use `faible/moyen/fort` and the same column names as `mesures_brutes.csv`? Will a `comparison_summary.csv` with p-values be provided?
3. **Binome 3:** is `modele_final.pkl` final, given it trails the persistence baseline on validation and test? Is a retrained version planned? (If the pickle is replaced, only `models/` changes.)
4. **Binome 2:** will a larger or live campaign replace the 144-window dataset?
5. **Team:** UI language (English or French)?

## 20. Report back when finished

List of files created, any deviation from this brief and why, answers or assumptions for section 19, and screenshots of each page.
