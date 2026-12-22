# Real-Time GTFS Transit Intelligence System with Spatial-Temporal Bus Delay Forecasting & Dynamic Commute Routing

An advanced, machine learning-driven public transit intelligence platform that ingests open GTFS (General Transit Feed Specification) static feeds and GTFS-Realtime (GTFS-RT) live telemetry streams. The system snaps bus stops onto spatial road network graphs using OpenStreetMap (OSM) to compute actual street-segment distances rather than straight-line Euclidean approximations, models cascading route congestion using spatial-temporal lag-window features, and integrates a proactive conversational commuter assistant powered by a lightweight LLM.

---

## 1. System Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                        DATA INGESTION LAYER                            │
│  - Static GTFS (agency, routes, trips, stops, stop_times, shapes)      │
│  - Authentic NWKRTC Timetable Digitization (8 Regional Bus Boards)     │
│  - Real-Time GTFS-RT Streaming Emulator (TripUpdates, VehiclePositions)│
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                  SPATIAL ROAD NETWORK GRAPH ENGINE                     │
│  - OpenStreetMap (OSM) Graph with Physical Edge Lengths & Speeds       │
│  - Bus Stop Snapping (Nearest Neighbor / Haversine Projection)         │
│  - Road-Segment Distance vs Euclidean Straight-Line Distance           │
│  - Network Tortuosity Index (tau = d_road / d_euclidean)               │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│               SPATIAL-TEMPORAL FEATURE ENGINEERING                     │
│  - Lag Windows: Prev Stop (t-1), 2nd Prev (t-2), Rolling Avg (3 stops) │
│  - Cascading Delay Propagation & Delay Acceleration                    │
│  - Road Type Hierarchy (Trunk, Secondary, Tertiary, Residential)      │
│  - Temporal Factors: Peak Hour, Weekend Tourist Influx, Weather Shocks │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     MACHINE LEARNING MODEL HUB                         │
│  - Linear Regression (Baseline)                                        │
│  - Random Forest Regressor & Classifier                                │
│  - Gradient Boosting Regressor (GBM)                                   │
│  - XGBoost Regressor & Multi-Class Classifier                          │
│  - LightGBM Spatial-Temporal Lag Model (MAE: 0.99 min | F1: 0.920)     │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     COMMUTER ASSISTANT & UX LAYER                      │
│  - Proactive Commuter Alerting (Triggered when Delay > 20 mins)        │
│  - Multi-Modal Transfers: Konkan Railway DEMU, River Ferries, Bypasses │
│  - Interactive Streamlit Dashboard with Live Pydeck Map & Telemetry    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Mathematical Formulations

### 2.1 Euclidean vs. Road Network Distance
Euclidean distance treats travel as an unobstructed straight-line chord:
$$d_{\text{euc}} = 2 R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos \phi_1 \cos \phi_2 \sin^2\left(\frac{\Delta \lambda}{2}\right)} \right)$$

In real urban and coastal environments, physical obstacles (rivers, estuaries, hills) require buses to follow road network graphs $\mathcal{G} = (\mathcal{V}, \mathcal{E})$:
$$d_{\text{road}} = \sum_{e \in \mathcal{P}^*} \text{length}(e)$$
where $\mathcal{P}^* = \arg\min_{\mathcal{P}} \sum_{e \in \mathcal{P}} w(e)$ is the shortest path computed via Dijkstra's algorithm.

The **Network Tortuosity Index** ($\tau$) measures route circuity:
$$\tau = \frac{d_{\text{road}}}{d_{\text{euc}}} \ge 1.0$$
*In coastal Uttara Kannada (e.g. Kumta to Aghanashini), $\tau$ reaches up to **1.62x**, causing Euclidean distance to underestimate travel distance by more than 38%!*

### 2.2 Cascading Route Delay Modeling
Buses operate sequentially along routes. Delays at upstream stops cascade downstream unless absorbed by scheduled buffer slack ($t_{\text{slack}}$):
$$D_k = \max\left(0, \; \gamma \cdot D_{k-1} + \Delta t_{\text{slowdown}}(d_{\text{road}}, \tau, c) + \Delta t_{\text{weather}} + \Delta t_{\text{dwell}} - t_{\text{slack}} + \epsilon\right)$$
where:
- $D_{k-1}$ is the lag delay at the previous stop ($t-1$).
- $c \in [0, 1]$ is the traffic congestion factor.
- $\Delta t_{\text{weather}}$ represents weather delays (monsoon precipitation, fog).
- $\Delta t_{\text{dwell}}$ is the passenger boarding dwell time multiplier.

---

## 3. Machine Learning Model Benchmark Results

Models were trained and evaluated on 15,000 spatial-temporal transit trip samples across 17 engineered features:

| Algorithm | MAE (mins) | RMSE (mins) | $R^2$ Score | Accuracy | Macro F1-Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Linear Regression (Baseline)** | 1.562 | 2.172 | 0.925 | 92.4% | 0.903 |
| **Random Forest Regressor** | 1.061 | 1.334 | 0.972 | 92.9% | 0.909 |
| **Gradient Boosting (GBM)** | 0.994 | 1.244 | 0.975 | 91.4% | 0.897 |
| **XGBoost Regressor** | 1.005 | 1.263 | 0.975 | 93.6% | 0.919 |
| **LightGBM (Spatial-Temporal)** | **0.992** | **1.247** | **0.975** | **93.7%** | **0.920** |

### Ablation Study: Impact of Road Graph & Lag Features
- **Euclidean Distance Only:** MAE = 2.56 mins (Baseline)
- **+ OSM Road Graph Distance:** MAE = 1.69 mins (**34.0% error reduction**)
- **+ Full Spatial-Temporal Lag-Window:** MAE = 0.99 mins (**61.2% total error reduction**)

---

## 4. Authentic NWKRTC / KSRTC Regional Timetables Digitized

Extracted from authentic official transit schedules in Uttara Kannada:
1. **Gokarna NWKSRTC Bus Stand:** Direct shuttles to Kumta, Ankola, Gangavali, Belekan, Juga, Agragona, Hubli, Mysore, Mantralay.
2. **Kumta Central Bus Stand:** Local routes to Hegade, Kagal, Aghanashini, Moslesala, Masur, Vanalli.
3. **Chippihakla, Kimani & Katagal Routes:** Coastal and agricultural connectors.
4. **Honnavar & Yellapur Intercity Corridors:** South corridor connections to Bhatkal.
5. **Kumta - Siddapura Ghat Sector:** 44 daily services through Western Ghats passes.
6. **Kumta to Ankola & Karwar (NH-66):** High-frequency express buses.
7. **Special Bengaluru Intercity Sleepers & Volvos:** Long-distance interstate schedules.

---

## 5. Conversational Commuter Assistant & Multi-Modal Transfers

When the system predicts severe delays (**$>20$ minutes**), the assistant automatically triggers proactive alerts and recommends multi-modal transfers:
- **Konkan Railway Local Train (DEMU):** Board at Gokarna Road Station to reach Kumta in 18 minutes (saving up to 45 mins of highway gridlock).
- **Aghanashini - Tadadi Estuary Passenger Ferry:** Cross the river estuary in 10 minutes, avoiding a 34 km road detour.
- **Madangeri Cross Walking Bypass:** Walk 350m to parallel arterial corridor for express bypass services.

---

## 6. How to Run the Application

### Option A: Quick Launch (Windows Batch File)
Double click `run_app.bat` in `D:\gtfs_transit_system\run_app.bat`.

### Option B: Terminal Command
```powershell
$env:PYTHONPATH="D:\gtfs_transit_system;D:\site_packages"
& "C:\Users\Dell2025\AppData\Local\antigravity\python\5a1c45aafcb841ee\python.exe" -m streamlit run "D:\gtfs_transit_system\app.py" --server.port 8501
```

Open your browser at: `http://localhost:8501`

---

## 7. Automated Testing & Development Setup

Production runtime dependencies for Streamlit Community Cloud remain minimal in `requirements.txt`. Development and automated test dependencies are isolated in `requirements-dev.txt`.

### Install Test Dependencies
```bash
pip install -r requirements-dev.txt
```

### Run the Offline Test Suite
Run `pytest` from the repository root (`pytest.ini` configures `testpaths = tests` and `pythonpath = .`):
```bash
python -m pytest -v
```
All tests run deterministically offline using temporary directories (`tmp_path`) and mocked HTTP calls so `data/` is never modified.
