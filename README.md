![Sankranthi Pulse — Understanding the season beyond the celebration.](docs/banner.svg)

[![Verify regional intelligence](https://github.com/saishishirponnuru-stack/sankranthi-pulse/actions/workflows/verify.yml/badge.svg)](https://github.com/saishishirponnuru-stack/sankranthi-pulse/actions/workflows/verify.yml)

**What can a planner actually infer about January 2027?** Farmers reported delayed paddy purchases in Telangana in November. In Kerala, expanded pilgrimage services coexist with crowding concerns. Neither observation tells us how much a shop will sell in January. Sankranthi Pulse keeps the observation, interpretation and preparation decision separate.

[Watch the two-minute narrated walkthrough](https://github.com/saishishirponnuru-stack/sankranthi-pulse/raw/refs/heads/main/docs/demonstration.mp4) · [Read the offline brief](examples/season/brief.md) · [Inspect the evidence](data/evidence.json)

![Season overview showing the five-state matrix](docs/overview.png)

### Quick start · Python 3.12

```sh
git clone https://github.com/saishishirponnuru-stack/sankranthi-pulse.git
cd sankranthi-pulse
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on Linux. Then:

```sh
python -m pip install -r requirements.txt
python main.py --all --offline
python main.py --verify
python -m streamlit run dashboard.py
```

The first run prints a new bundle directory under `reports/`. Pass that path after `--verify` to check your run. Without a path, verification checks the shipped example. Open the local URL printed by Streamlit.

**Live Gemini:** Set `GOOGLE_API_KEY` or `GEMINI_API_KEY` in your environment or in a local copy of [.env.example](.env.example) named `.env`. Google takes precedence. Set `GEMINI_MODEL` to a model enabled for your account; the default request is `gemini-2.5-flash`. Try one state before a full run:

```sh
python main.py --state "Kerala" --live
python main.py --all --live
```

**Verification status:** No authorized Gemini credential was available in the release environment. No live response or model availability is claimed. The demo is narrated by Sarvam Ratan (bulbul:v3, en-IN). The demo and packaged reports are explicitly offline; failure never triggers an automatic fallback.

### Challenge coverage

| State | Cultural | Business | Harvesting / agriculture |
|---|---|---|---|
| Andhra Pradesh | Bhogi-season village celebrations | Inter-state travel | Paddy procurement |
| Telangana | Hyderabad kite celebrations | Transport and kite markets | Paddy purchases |
| Tamil Nadu | Pongal meals and community visits | Gift packs and holiday buses | Sugarcane procurement |
| Kerala | Makaravilakku pilgrimage | Visitor services | Paddy finance, without claiming a festival effect |
| Karnataka | Suggi and Ellu Bella | Transport cost context | Cane price disputes |

Every full run validates **15 distinct assessments**. Each has a rationale, conditional outlook, limitations, opportunities, risks, preparation and scoped references. [JSON](examples/season/report.json) preserves the dated evidence; [CSV](examples/season/matrix.csv) is the tabular export.

### How it works

```mermaid
flowchart LR
  E[Curated evidence] --> V[Validate scope and dates]
  V --> P[Versioned LangChain prompt]
  P --> G[Gemini structured output]
  V --> O[Explicit offline interpretation]
  G --> C[Validate citations, direction and coverage]
  O --> C
  C --> A[State and regional synthesis]
  A --> D[Dashboard and planner]
  A --> R[JSON, Markdown, CSV and manifest]
```

The challenge's prompt automation is implemented as observable analytical stages: scope, dated evidence, signal assessment, classification, conditional outlook, preparation and validation. It does not request hidden reasoning. See the [provider implementation](pulse/provider.py) and [technical and evidence guide](docs/guide.md).

### Explore the product

- **Season overview** compares states without ranking them. **Regional explorer**, **Business intelligence** and **Harvest watch** show the same report at different levels of detail.
- **Evidence explorer** filters by state, perspective, topic, publisher, publication interval and period. Expand a reference for its original source.
- **Readiness planner** changes the operational checklist when you change a hypothetical assumption, without inventing demand or revenue. [Planner preview](docs/planner.png).
- **Analysis studio** runs the full offline or live workflow and downloads the active report.

### Verification and limitations

```sh
python -m pip install -r requirements-dev.txt
python -m pytest --cov=pulse
ruff check main.py dashboard.py pulse tests
mypy pulse main.py
bandit -q -r pulse main.py dashboard.py
```

This is a curated **4 December 2026 snapshot**, not a live news feed or a public-opinion poll. Of 15 cells, 13 lack enough current directional evidence. A verified manifest detects inconsistencies, not factual truth or authorship. Windows and Ubuntu CI results are available from the badge above.

Developed by **P. Sai Shishir** ([@saishishirponnuru-stack](https://github.com/saishishirponnuru-stack)) for the SelfAttention.in Sankranthi Business Sentiment Challenge.
