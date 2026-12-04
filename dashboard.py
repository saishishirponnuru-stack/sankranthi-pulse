"""Interactive view of the same validated data contract as the CLI."""

import streamlit as st
from pydantic import ValidationError

from pulse.analysis import generate, sources
from pulse.contracts import DIMENSIONS, STATES
from pulse.planner import SCENARIOS, SECTORS, plan
from pulse.reports import render

st.set_page_config(
    page_title="Sankranthi Pulse · Season intelligence", page_icon="🌾", layout="wide"
)
records = sources()
if "report" not in st.session_state:
    st.session_state.report = generate(STATES)
report = st.session_state.report
pages = [
    "Season overview",
    "Regional explorer",
    "Business intelligence",
    "Harvest watch",
    "Readiness planner",
    "Evidence explorer",
    "Analysis studio",
]
st.sidebar.title("Sankranthi Pulse")
st.sidebar.caption("Understanding the season beyond the celebration.")
page = st.sidebar.radio("Workspace", pages)
st.sidebar.divider()
st.sidebar.caption(f"{report.mode.replace('_', ' ')}  ·  As of {report.as_of}")
st.caption("SOUTH INDIA   /   JANUARY 2027")
st.title(page.capitalize())


def source_card(s):
    with st.expander(f"{s.id} · {s.topic} — {s.title}"):
        st.write(s.summary)
        st.caption(f"{s.publisher} · {s.published or 'Undated'} · {s.period} · {s.signal}")
        st.write(s.limitation)
        st.link_button("Read original source", s.url)


def assessment(r):
    st.subheader(r.state + " · " + r.dimension)
    st.caption(r.sentiment.replace("_", " "))
    st.write(r.rationale)
    st.write("**Conditional outlook.**", r.outlook)
    st.write("**Opportunity.**", r.opportunity)
    st.write("**Risk.**", r.risk)
    st.write("**Prepare.**", r.preparation)
    st.caption(r.limitation)
    for s in records:
        if s.id in r.refs:
            source_card(s)


if page == pages[0]:
    st.image(
        "docs/season-banner.png",
        width="stretch",
        alt="Sankranthi Pulse: Understanding the season beyond the celebration.",
    )
    for col, (label, value) in zip(
        st.columns(3),
        [
            ("States covered", len(report.states)),
            ("Regional assessments", len(report.assessments)),
            ("Evidence records", len(records)),
        ],
        strict=True,
    ):
        col.metric(label, value, border=True)
    st.subheader("Regional sentiment matrix")
    matrix = [
        {
            "State": state,
            **{
                r.dimension: r.sentiment.replace(
                    "INSUFFICIENT_EVIDENCE", "Insufficient evidence"
                ).title()
                for r in report.assessments
                if r.state == state
            },
        }
        for state in report.states
    ]
    st.dataframe(
        matrix,
        hide_index=True,
        alt="State-by-dimension assessment of current directional evidence.",
    )
    st.write(report.regional_outlook)
elif page in pages[1:4]:
    state = st.selectbox("State", report.states)
    dim = (
        st.radio("Perspective", DIMENSIONS, horizontal=True)
        if page == pages[1]
        else ("Business" if page == pages[2] else "Agriculture")
    )
    assessment(next(r for r in report.assessments if r.state == state and r.dimension == dim))
elif page == pages[4]:
    st.write("Change hypothetical operating conditions. These choices are not forecasts.")
    left, right = st.columns(2)
    state = left.selectbox("State", STATES)
    sector = right.selectbox("Sector", list(SECTORS))
    choices = st.multiselect("Hypothetical assumptions", list(SCENARIOS), default=["Higher demand"])
    result = plan(state, sector, choices, records)
    st.subheader("Preparation checklist")
    st.write(result["priority"])
    for name, (risk, action) in zip(choices, result["scenarios"], strict=True):
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.write(risk, action)
    st.subheader("Regional evidence")
    for s in result["evidence"]:
        source_card(s)
elif page == pages[5]:
    term = st.text_input("Search evidence by ID, topic or keyword").casefold()
    cols = st.columns(3)
    state = cols[0].selectbox("State", ["All", *STATES])
    dimension = cols[1].selectbox("Perspective", ["All", *DIMENSIONS])
    period = cols[2].selectbox("Period", ["All", "Current", "Historical", "Tradition"])
    with st.expander("More filters"):
        publisher = st.selectbox("Publisher", ["All", *sorted({s.publisher for s in records})])
        topic = st.selectbox("Sector or crop", ["All", *sorted({s.topic for s in records})])
        dates = st.date_input("Publication date range (optional)", value=[])
    matches = [
        s
        for s in records
        if term in s.model_dump_json().casefold()
        and all(
            f == "All" or f == v
            for f, v in [
                (state, s.state),
                (dimension, s.dimension),
                (period, s.period),
                (publisher, s.publisher),
                (topic, s.topic),
            ]
        )
        and (not dates or (s.published and dates[0] <= s.published <= dates[-1]))
    ]
    st.caption(f"{len(matches)} matching records")
    for s in matches:
        source_card(s)
else:
    st.write(
        "Run the five-state workflow or download the active report. A failed live run never replaces the report."
    )
    st.code(
        "Scoped evidence → LangChain prompt → Gemini structured output → citation & coverage checks"
    )
    mode = st.radio("Execution mode", ["Offline example", "Live Gemini"], horizontal=True)
    if st.button("Run analysis", type="primary"):
        try:
            with st.spinner("Validating the regional report…"):
                fresh = generate(STATES, mode == "Live Gemini")
            st.session_state.report = report = fresh
            st.success(f"Validated {len(report.assessments)} assessments.")
        except ValidationError:
            st.error("Invalid structured result. Previous report retained.")
        except ValueError as exc:
            st.error(str(exc))
    st.caption(
        f"Active report: {report.mode} · {report.run_id} · {report.model or 'No model used'}"
    )
    for name, data in render(report).items():
        st.download_button("Download " + name, data, file_name=name)
