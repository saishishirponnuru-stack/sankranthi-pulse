![Sankranthi Pulse — Understanding the season beyond the celebration.](docs/banner.svg)

[![Verify regional intelligence](https://github.com/saishishirponnuru-stack/sankranthi-pulse/actions/workflows/verify.yml/badge.svg)](https://github.com/saishishirponnuru-stack/sankranthi-pulse/actions/workflows/verify.yml)

**What can a planner actually infer about January 2027?** Farmers reported delayed paddy purchases in Telangana in November. In Kerala, expanded pilgrimage services coexist with crowding concerns. Neither observation tells us how much a shop will sell in January. Sankranthi Pulse keeps the observation, interpretation and preparation decision separate.

[Watch the two-minute narrated walkthrough](https://github.com/saishishirponnuru-stack/sankranthi-pulse/raw/refs/heads/main/docs/demonstration.mp4) · [Read the offline brief](examples/season/brief.md) · [Inspect the evidence](data/evidence.json)

![Season overview showing the five-state matrix](docs/overview.png)

### Quick start · Python 3.12

1. **Clone and enter the project.**

   ```sh
   git clone https://github.com/saishishirponnuru-stack/sankranthi-pulse.git
   cd sankranthi-pulse
   ```

2. **Create and activate a virtual environment.** In Windows PowerShell:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On Linux:

   ```sh
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install and run all 15 assessments offline.**

   ```sh
   python -m pip install -r requirements.txt
   python main.py --all --offline
   python main.py --verify
   ```

   Verification defaults to the [packaged offline example](examples/season/brief.md). To check a new run, pass its printed bundle directory after `--verify`.

4. **Inspect genuine Gemini results or run your own.** [Saved live examples and content review](examples/live/README.md) cover Andhra Pradesh and Telangana. Both used **gemini-3.6-flash**. Google reported a daily quota limit on Tamil Nadu; **no completed five-state live report is claimed**.

   ```sh
   python main.py --verify examples/live/andhra-pradesh
   python main.py --verify examples/live/telangana
   ```

   For fresh generation, configure an authorized key in your environment or a local copy of [.env.example](.env.example) named `.env`. `GOOGLE_API_KEY` takes precedence over `GEMINI_API_KEY`. Override `GEMINI_MODEL` only if needed.

   ```sh
   python main.py --state "Kerala" --live
   python main.py --all --live
   ```

   After an interruption, append `--resume PATH` to the full live command, replacing PATH with the printed state-checkpoint directory. Verified matching states are reused. A quota failure does not produce an offline substitute.

5. **Open the dashboard.**

   ```sh
   python -m streamlit run dashboard.py
   ```

   Compare the [three time perspectives](docs/time-perspectives.png) in **Season overview**. In **Analysis studio**, open a saved live state without spending quota.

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

The challenge's prompt automation is implemented as observable analytical stages: scope, dated evidence, signal assessment, classification, conditional outlook, preparation and validation. It does not request hidden reasoning. Find the actual [SYSTEM prompt](pulse/provider.py#L19), [LangChain/Gemini structured-output chain](pulse/provider.py#L100), [state and evidence checks](pulse/provider.py#L32), and [safe provider diagnostics](pulse/diagnostics.py). The [CLI](main.py) and [dashboard](dashboard.py) are the executable entry points; see the [technical and evidence guide](docs/guide.md).

### Explore the product

- **Season overview** compares states without ranking them. **Regional explorer**, **Business intelligence** and **Harvest watch** show the same report at different levels of detail.
- **Evidence explorer** filters by state, perspective, topic, publisher, publication interval and period. Expand a reference for its original source.
- **Readiness planner** changes the operational checklist when you change a hypothetical assumption, without inventing demand or revenue. [Planner preview](docs/planner.png).
- **Analysis studio** runs the full offline or live workflow and downloads the active report.

### Repository map

```text
main.py · dashboard.py       CLI and Streamlit entry points
pulse/                      contracts, provider, diagnostics, analysis, planner, exports
data/                       current registry and legacy verification snapshot
examples/season/            full offline suite
examples/live/              individually verified state bundles
tests/ · .github/workflows/  regression tests and cross-platform CI
docs/                       methodology, screenshots and narrated walkthrough
```

### Verification and limitations

44 tests passed locally; 95% statement coverage of the core package. The Streamlit regression switches from a saved live state back to the full offline report. The CI badge links to the actual hosted results.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest --cov=pulse
ruff check main.py dashboard.py pulse tests
mypy pulse main.py
bandit -q -r pulse main.py dashboard.py
```

This is a curated **4 December 2026 snapshot**, not a live news feed or a public-opinion poll. The 37 records support five negative and one mixed current assessment; nine remain insufficient. Every cell still has a conditional planning outlook. A verified manifest detects inconsistencies, not factual truth or authorship. Windows and Ubuntu CI results are available from the badge above.

Developed by **P. Sai Shishir** ([@saishishirponnuru-stack](https://github.com/saishishirponnuru-stack)) for the SelfAttention.in Sankranthi Business Sentiment Challenge.
