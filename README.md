# EvacAI: Emergency Infrastructure Intelligence Platform

When a fire breaks out in a hospital or a panic triggers a stampede in a metro station, the layout of the building is just as critical as the emergency response. A single dead-end corridor or a delayed alarm can be the difference between a safe evacuation and a tragedy. 

EvacAI is an infrastructure intelligence platform built to predict evacuation risks, detect architectural bottlenecks, and simulate redesigns before a building is even poured in concrete. I built this to take machine learning out of the Jupyter notebook and put it into a production-grade, interactive tool that a civil engineer or safety inspector could actually use.

## 📸 Demo

![Live Risk Analysis Dashboard](assets/tab1_risk_analysis.png)

![Digital Twin Simulator](assets/tab2_digital_twin.png)

![Monte Carlo Stress Test](assets/tab3_monte_carlo.png)

## 🔴 The Problem

We usually figure out a building has bad emergency egress *after* something goes wrong. Current fire safety audits rely heavily on static spreadsheets, rule-of-thumb codes (like max travel distance), and incredibly expensive, slow pedestrian dynamics simulators (like Pathfinder). 

I wanted to bridge the gap between static rule-checks and heavy physics engines by using machine learning as a fast, predictive proxy for evacuation safety.

## 🗄️ Why Synthetic Data?

Real-world datasets of buildings burning down or panicking crowds are (thankfully) rare, heavily siloed, and mostly proprietary. 

To train these models, I generated a synthetic dataset of 100,000 infrastructure simulations. This wasn't just `np.random.rand()`; the generation logic respected realistic architectural constraints (e.g., you can't have a 500m exit distance in a small clinic). 

**The tradeoff:** Synthetic data means the models learn the *rules of the simulation*, not absolute real-world physics. It makes the system an excellent comparative tool (e.g., "Design B is 20% safer than Design A") rather than an absolute truth oracle.

## 🏗️ System Architecture

The project is broken into a backend ML inference engine and a Streamlit frontend, decoupled logically so the models could be dropped into a FastAPI backend later if needed.

- **Frontend:** Streamlit with a heavily customized CSS layer to strip out the default "data app" look and feel like a modern SaaS dashboard (think Palantir/Datadog aesthetics with glassmorphism).
- **Backend Inference:** `scikit-learn` pipeline with pre-trained models loaded via Streamlit's `@st.cache_resource` to keep the UI snappy.
- **Simulation Engine:** Custom Monte Carlo runner and Digital Twin comparator built in `pandas` and `numpy`.
- **Visualizations:** Plotly Go (not Plotly Express) for granular control over aesthetics, styling, and animations.

## 🧬 Feature Engineering

The models take in 17 features split across three domains:

**Structural:** 
- `building_type` (Hospital, Airport, Mall, Metro, Stadium)
- `dead_ends`, `junctions`, `loops`, `turns`, `path_length`
- `corridor_density`, `exit_distance`, `num_exits`, `stair_capacity`

**Human Factors:**
- `crowd_size`, `vulnerable_population` (critical for hospitals)
- `alarm_delay`, `staff_availability`

**Environmental:**
- `smoke_visibility`, `power_failure_risk`, `exit_blockage`

## 🧠 Models Under the Hood

Instead of a monolithic model, I split the pipeline into specialized estimators:

1. **Risk Classifier (`optimized_rf_model.pkl`):** A hyperparameter-tuned Random Forest that classifies the situation into Easy, Medium, Hard, or Critical risk. 
2. **Evacuation Time Regressor (`rf_time.pkl`):** A separate RF Regressor specifically trained to predict the continuous time (in minutes) it takes to clear the building.
3. **Anomaly Detector (`anomaly_detection_model.pkl`):** An Isolation Forest trained on the structural features to flag weird, outlier building designs (e.g., a stadium with 1 exit and 20 dead ends).
4. **Baseline & OOB (`rf_model.pkl`, `rf_oob_model.pkl`):** Used in the Diagnostics tab to compare the optimized model against a baseline and check out-of-bag generalization.

## 🔬 Evaluation & Diagnostics

I didn't want this to be a black box, so I built a dedicated "Diagnostics" tab right into the product:

- **OOB Score Tracking:** Kept an eye on out-of-bag scores during training to catch overfitting early without eating up a huge holdout set.
- **SHAP Explainability:** Used TreeExplainer to generate waterfall plots. If the model says a hospital is "Critical", SHAP values show exactly *why* (e.g., alarm delay pushed the score up by 25%).
- **Fairness Audits:** Built a module to check if the model was biased against specific `building_type`s (e.g., always flagging Metros as Critical regardless of the inputs).
- **Monte Carlo Stress Testing:** A UI tab that lets you run 1,000+ randomized simulations to see how the model behaves at scale under noise.

## 🖥️ Streamlit Productization

Streamlit is great for prototypes, but terrible for production apps if you leave the defaults. 
I fought Streamlit's constraints to build a real product experience:
- Built a custom enterprise design system in CSS (glassmorphism, gradient accents, no neon/gaming tropes).
- Created a custom stateful sidebar that auto-fills realistic parameter defaults when you switch `building_type` (e.g., picking "Hospital" lowers stair capacity and increases vulnerable population).
- Routed the app via custom tabs instead of native multi-page apps to keep the state management simple and the UI fast.

## 📂 Project Structure

```text
EvacAI/
├── app.py                      # Main Streamlit router and UI layout
├── requirements.txt            # Python dependencies
├── models/                     # Serialized scikit-learn models
│   ├── encoder.pkl
│   ├── rf_model.pkl
│   ├── optimized_rf_model.pkl
│   ├── rf_time.pkl
│   └── anomaly_detection_model.pkl
└── utils/
    ├── __init__.py
    ├── models.py               # Inference, caching, safety scoring logic
    ├── simulator.py            # Monte Carlo and Digital Twin engines
    ├── charts.py               # Custom Plotly visualization wrappers
    └── ui_components.py        # CSS injection and raw HTML/UI components
```

## 🚀 Installation & Running Locally

1. Clone the repo:
```bash
git clone https://github.com/yourusername/EvacAI.git
cd EvacAI
```

2. Create a virtual environment and install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
```

3. Run the app:
```bash
streamlit run app.py
```
The dashboard will open at `http://localhost:8501`.

## 🛠️ Honest Engineering Tradeoffs

- **Synthetic Data Limitations:** Because the data is synthetic, the evacuation time predictions are proportional/relative rather than absolute empirical truths. 
- **Streamlit vs. React:** I used Streamlit for speed of iteration on the ML side. If this were a real B2B SaaS, I'd rip out the frontend, wrap `models.py` in FastAPI, and build a React/Next.js client. Streamlit's re-render model makes managing complex state (like the Digital Twin comparison) slightly clunky.
- **Random Forest vs. Deep Learning:** I stuck with tree-based models instead of neural networks because tabular data heavily favors trees, and TreeSHAP is incredibly fast for generating real-time explanations in the UI.

## 💡 Lessons Learned

- **UI/UX matters for ML:** An accurate model with a bad UI gets ignored. Building the custom CSS and the "Digital Twin" comparison view took as much time as tuning the Random Forest, but it made the app 10x more convincing.
- **Plotly is fragile in Streamlit:** Plotly's API updates (like deprecating `titlefont`) can break a Streamlit app silently. I learned to wrap visualizations in strict `try/except` blocks to prevent the whole dashboard from white-screening.
- **State Management:** Streamlit's execution model means you have to be very careful with `st.session_state`. Managing the state between the live analysis and the Digital Twin required careful key management to avoid infinite rerun loops.

## 🔮 What I'd Improve Next

1. **CAD/IFC Parser:** Right now, users manually input "dead ends" or "path length". The next step is building a parser that ingests an IFC (Industry Foundation Classes) architectural file and automatically extracts these geometric features.
2. **PostgreSQL Integration:** Add a real database to save building profiles and track analysis history over time instead of relying entirely on ephemeral session state.
3. **Dockerization & CI/CD:** Wrap the app in a Docker container and set up GitHub Actions to run the syntax checks and deploy to GCP/AWS on push.
