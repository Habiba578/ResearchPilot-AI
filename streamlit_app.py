
import json
import html
import os
import streamlit as st
import pandas as pd

# ==================================================
# PUBLIC DEMO CONFIGURATION
# ==================================================

try:
    PUBLIC_DEMO_MODE = (
        str(st.secrets.get("PUBLIC_DEMO_MODE", "false")).lower()
        == "true"
    )
except Exception:
    PUBLIC_DEMO_MODE = (
        os.getenv("PUBLIC_DEMO_MODE", "false").lower() == "true"
    )

from tools.report_generator import generate_pdf_report
from agent.react_agent import ResearchAgent
from tools.citation_analysis import analyze_citations
from tools.research_gap import (
    analyze_research_gaps,
    identify_gap_categories,
    calculate_opportunity_scores
)
from tools.paper_comparison import compare_papers
from tools.paper_details import format_paper_details
from database.history import (
    save_research,
    get_research_history,
    get_research_by_id
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="ResearchPilot AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>
/* =========================================================
   RESEARCHPILOT AI — MODERN NAVY / VIOLET THEME
   Styling only: no agent, tool, database, or research logic.
   ========================================================= */

:root {
    --rp-bg: #0b1020;
    --rp-panel: #111a2e;
    --rp-panel-soft: #162238;
    --rp-border: rgba(148, 163, 184, 0.18);
    --rp-text: #e8eefb;
    --rp-muted: #9aa9c2;
    --rp-purple: #8b5cf6;
    --rp-blue: #38bdf8;
}

/* Main canvas */
.stApp {
    background:
        radial-gradient(circle at 85% 0%, rgba(91, 63, 173, 0.16), transparent 28rem),
        linear-gradient(135deg, #0b1020 0%, #0d1528 55%, #10172a 100%);
    color: var(--rp-text);
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Typography */
h1, h2, h3, h4 {
    color: #f4f7ff !important;
    letter-spacing: -0.025em;
}
p, label, .stMarkdown, [data-testid="stCaptionContainer"] {
    color: #d5deee;
}
[data-testid="stCaptionContainer"] {
    color: var(--rp-muted) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101a2d 0%, #0c1425 100%);
    border-right: 1px solid var(--rp-border);
}
section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    color: #9fb0ca;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
section[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 10px;
    padding: 0.45rem 0.65rem;
    transition: background 160ms ease, border 160ms ease;
}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(139, 92, 246, 0.13);
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(25, 39, 64, 0.96), rgba(17, 27, 46, 0.96));
    border: 1px solid var(--rp-border);
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.16);
    min-height: 112px;
}
[data-testid="stMetricLabel"] {
    color: #aebbd0 !important;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #f7f9ff !important;
    font-weight: 750;
}
[data-testid="stMetricDelta"] {
    color: #67e8b5 !important;
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid rgba(139, 92, 246, 0.48);
    font-weight: 650;
    padding: 0.58rem 1rem;
    transition: all 160ms ease;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(100deg, #7652e8, #477ce8);
    color: white;
    border: 0;
    box-shadow: 0 7px 18px rgba(93, 83, 220, 0.24);
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #a78bfa;
    transform: translateY(-1px);
}

/* Inputs and selectors */
.stTextInput input, .stNumberInput input, .stTextArea textarea,
.stSelectbox [data-baseweb="select"], .stMultiSelect [data-baseweb="select"] {
    background: #111d32 !important;
    color: #edf3ff !important;
    border-color: #34445f !important;
    border-radius: 10px !important;
}
[data-baseweb="popover"], [data-baseweb="menu"] {
    background: #17243a !important;
}
[data-baseweb="option"] {
    color: #e8eefb !important;
}

/* Containers, expanders, tables and charts */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(18, 29, 49, 0.72);
    border: 1px solid var(--rp-border);
    border-radius: 15px;
}
[data-testid="stExpander"] {
    background: rgba(18, 29, 49, 0.65);
    border: 1px solid var(--rp-border);
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid var(--rp-border);
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stPlotlyChart"], [data-testid="stArrowVegaLiteChart"] {
    background: rgba(18, 29, 49, 0.65);
    border: 1px solid var(--rp-border);
    border-radius: 14px;
    padding: 0.5rem;
}

/* Status messages */
[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid var(--rp-border);
}

/* Dividers and footer */
hr {
    border-color: rgba(148, 163, 184, 0.18) !important;
}
.rp-brand {
    padding: 1rem 0.9rem;
    margin-bottom: 0.8rem;
    border: 1px solid rgba(139, 92, 246, 0.28);
    border-radius: 15px;
    background: linear-gradient(135deg, rgba(111, 78, 210, 0.22), rgba(56, 189, 248, 0.08));
}
.rp-brand-title {
    color: #f8faff;
    font-size: 1.12rem;
    font-weight: 800;
    letter-spacing: -0.02em;
}
.rp-brand-subtitle {
    color: #aebbd0;
    font-size: 0.78rem;
    margin-top: 0.2rem;
}
/* Keep narrow screens comfortable */
@media (max-width: 768px) {
    .block-container {
        padding-top: 1.1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

/* ===== Layout redesign: cards, sections, timeline ===== */
.block-container { max-width: 1440px; padding-top: 1.6rem; }
.rp-hero {
    padding: 1.55rem 1.7rem; border-radius: 22px; margin: .35rem 0 1.35rem;
    background: linear-gradient(115deg, rgba(91,70,180,.30), rgba(33,133,184,.16)),
                #111c31;
    border: 1px solid rgba(157,145,255,.25);
    box-shadow: 0 14px 34px rgba(0,0,0,.18);
}
.rp-eyebrow { color:#a99aff; text-transform:uppercase; letter-spacing:.14em;
    font-size:.72rem; font-weight:800; margin-bottom:.45rem; }
.rp-hero h2 { margin:0; font-size:1.75rem; color:#f6f8ff; }
.rp-hero p { color:#aebbd0; margin:.45rem 0 0; }
.rp-section-label { color:#9eacbf; font-size:.75rem; text-transform:uppercase;
    letter-spacing:.13em; font-weight:800; margin:.5rem 0 .55rem; }
.rp-paper-card {
    background:linear-gradient(145deg,rgba(25,39,64,.98),rgba(15,25,43,.98));
    border:1px solid rgba(148,163,184,.19); border-radius:16px;
    padding:1.05rem 1.2rem; margin:.65rem 0;
}
.rp-paper-title { color:#f4f7ff; font-size:1.02rem; font-weight:750; line-height:1.45; }
.rp-paper-meta { color:#aab8ce; font-size:.82rem; margin-top:.45rem; }
.rp-chip { display:inline-block; padding:.25rem .58rem; margin:.35rem .28rem 0 0;
    border-radius:999px; color:#dce7ff; background:rgba(119,103,225,.18);
    border:1px solid rgba(139,124,246,.25); font-size:.73rem; }
.rp-timeline { border-left:2px solid rgba(139,124,246,.48); margin:.5rem 0 .5rem .7rem;
    padding-left:1.15rem; }
.rp-timeline-card { background:rgba(20,32,53,.88); border:1px solid rgba(148,163,184,.16);
    border-radius:13px; padding:.85rem 1rem; margin:0 0 .85rem; }
.rp-history-card { background:linear-gradient(140deg,rgba(25,39,64,.96),rgba(16,27,46,.96));
    border:1px solid rgba(148,163,184,.18); border-radius:15px;
    padding:1rem 1.1rem; margin:.55rem 0; }
.rp-history-topic { color:#f2f6ff; font-weight:750; font-size:.98rem; }
.rp-muted { color:#9eacc2; font-size:.8rem; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:16px; }
div[data-testid="stTabs"] button { font-weight:650; }
.stTextInput input, .stTextArea textarea { min-height:3rem; }

/* Refined tables: deep slate body, violet-blue header, readable hover state */
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: #111c30 !important;
    border: 1px solid rgba(139, 156, 190, .28) !important;
    border-radius: 14px !important;
    box-shadow: 0 10px 26px rgba(0, 0, 0, .16);
}
[data-testid="stDataFrame"] > div,
[data-testid="stTable"] > div { border-radius: 14px !important; }
[data-testid="stDataFrame"] [role="columnheader"],
[data-testid="stTable"] thead tr th {
    background: #26365a !important;
    color: #f4f6ff !important;
    font-weight: 750 !important;
}
[data-testid="stDataFrame"] [role="gridcell"],
[data-testid="stTable"] tbody tr td {
    color: #e6edf9 !important;
}
[data-testid="stDataFrame"] [role="row"]:hover,
[data-testid="stTable"] tbody tr:hover { background: rgba(120, 105, 220, .13) !important; }

/* Expanders remain interactive and visibly respond to hover */
[data-testid="stExpander"] {
    background: linear-gradient(135deg, rgba(25, 39, 65, .96), rgba(16, 27, 46, .96)) !important;
    border: 1px solid rgba(139, 156, 190, .24) !important;
    border-radius: 14px !important;
    margin: .55rem 0 !important;
}
[data-testid="stExpander"] summary {
    color: #edf2ff !important;
    font-weight: 700 !important;
    padding: .45rem .25rem !important;
}
[data-testid="stExpander"] summary:hover { color: #c4b5fd !important; }
[data-testid="stExpander"] details[open] { border-color: rgba(139, 124, 246, .55) !important; }

/* More balanced page spacing and consistent text contrast */
[data-testid="stCaptionContainer"] p { color: #aab8ce !important; }
.stMarkdown p { line-height: 1.65; }
.stButton > button:focus, .stDownloadButton > button:focus {
    box-shadow: 0 0 0 .2rem rgba(139, 92, 246, .22) !important;
}
</style>
""", unsafe_allow_html=True)




# ==================================================
# REUSABLE PRESENTATION HELPERS (UI ONLY)
# ==================================================

def page_hero(eyebrow, title, subtitle):
    st.markdown(
        f"""
        <div class="rp-hero">
            <div class="rp-eyebrow">{html.escape(str(eyebrow))}</div>
            <h2>{html.escape(str(title))}</h2>
            <p>{html.escape(str(subtitle))}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_paper_card(paper, index=None):
    title = html.escape(str(paper.get("title") or "Untitled"))
    authors = paper.get("authors", [])
    if isinstance(authors, list):
        authors_text = ", ".join(str(author) for author in authors) or "Authors unavailable"
    else:
        authors_text = str(authors or "Authors unavailable")
    authors_text = html.escape(authors_text)
    year = html.escape(str(paper.get("year") or "Year unavailable"))
    citations = html.escape(str(paper.get("citations", 0) or 0))
    prefix = f"{index}. " if index is not None else ""
    st.markdown(
        f"""
        <div class="rp-paper-card">
            <div class="rp-paper-title">{prefix}{title}</div>
            <div class="rp-paper-meta">{authors_text}</div>
            <span class="rp-chip">📅 {year}</span>
            <span class="rp-chip">✦ {citations} citations</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    if paper.get("doi") or paper.get("openalex_id"):
        links = []
        if paper.get("doi"):
            doi = html.escape(str(paper["doi"]), quote=True)
            links.append(f'<a href="{doi}" target="_blank">Open DOI ↗</a>')
        if paper.get("openalex_id"):
            openalex = html.escape(str(paper["openalex_id"]), quote=True)
            links.append(f'<a href="{openalex}" target="_blank">View on OpenAlex ↗</a>')
        st.markdown(" · ".join(links), unsafe_allow_html=True)


def activity_label(activity_type):
    value = str(activity_type or "Activity").lower()
    if "observation" in value:
        return "👁️ Observation"
    if "action" in value or "tool" in value:
        return "🛠️ Tool Action"
    if "reflection" in value:
        return "🧠 Reflection"
    if "recover" in value or "retry" in value:
        return "🔄 Recovery"
    if "valid" in value:
        return "🛡️ Validation"
    if "decision" in value or "think" in value or "plan" in value:
        return "💡 Agent Decision"
    return f"⚙️ {html.escape(str(activity_type or 'Activity'))}"


# ==================================================
# SESSION STATE
# ==================================================

if "research_result" not in st.session_state:
    st.session_state.research_result = None

if "research_query" not in st.session_state:
    st.session_state.research_query = ""


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown("""
    <div class="rp-brand">
        <div class="rp-brand-title">🔬 ResearchPilot AI</div>
        <div class="rp-brand-subtitle">Academic Research Assistant</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "New Research",
            "Research Explorer",
            "Research Gap Analysis",
            "Agent Activity",
            "Reflection Monitor",
            "Research Reports"
        ]
    )

    st.divider()

    st.info(
        "Custom ReAct Agent\n\n"
        "Reflection Engine\n\n"
        "Source Validation\n\n"
        "Error Recovery"
    )

    st.caption("ResearchPilot AI | Version 1.0.0")


# ==================================================
# COMMON RESEARCH DATA
# ==================================================

result = st.session_state.research_result

papers = (
    result.get("result", {}).get("papers", [])
    if result else []
)

reflection = (
    result.get("reflection") or {}
    if result else {}
)

validation = (
    result.get("validation") or {}
    if result else {}
)

activity = (
    result.get("activity", [])
    if result else []
)


# ==================================================
# HEADER
# ==================================================

st.title("🔬 ResearchPilot AI")
st.caption(
    "Custom ReAct & Self-Reflection Academic Research Assistant"
)
if PUBLIC_DEMO_MODE:
    st.info(
        "Public UI Demonstration Mode: "
        "This deployment demonstrates the application interface. "
        "Full AI execution with Ollama Granite is available "
        "in the local version."
    )

# ==================================================
# PAGE 1: DASHBOARD
# ==================================================

if page == "Dashboard":

    page_hero("WORKSPACE OVERVIEW", "Your Research Command Center",
              "Track research discovery, source quality and agent execution in one place.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📚 Papers Found", len(papers))
    col2.metric("🛡️ Valid Sources", validation.get("valid_count", 0))
    col3.metric("🔄 Recovery Attempts", result.get("retries", 0) if result else 0)
    col4.metric("⚡ Research Status",
                "Success" if result and result.get("success") else "Waiting")

    st.markdown('<div class="rp-section-label">How ResearchPilot works</div>',
                unsafe_allow_html=True)
    stages = st.columns(6)
    stage_data = [
        ("01", "Plan", "Understand task"),
        ("02", "Action", "Choose a tool"),
        ("03", "Observe", "Read tool result"),
        ("04", "Reflect", "Check quality"),
        ("05", "Validate", "Verify sources"),
        ("06", "Recover", "Retry if needed"),
    ]
    for col, (number, name, detail) in zip(stages, stage_data):
        with col:
            st.markdown(
                f"""<div class="rp-history-card" style="text-align:center;min-height:112px">
                <div class="rp-eyebrow">{number}</div>
                <div class="rp-paper-title">{name}</div>
                <div class="rp-muted">{detail}</div></div>""",
                unsafe_allow_html=True
            )

    st.markdown('<div class="rp-section-label">Latest research run</div>',
                unsafe_allow_html=True)
    if result:
        left, right = st.columns([1.35, 1])
        with left:
            st.markdown("### Current research")
            st.write(f"**Topic:** {st.session_state.research_query or 'Not available'}")
            status_text = "Completed successfully" if result.get("success") else "Needs review"
            st.write(f"**Execution status:** {status_text}")
            st.write(f"**Reflection:** {reflection.get('message', 'Unavailable')}")
            if result.get("result", {}).get("calculation"):
                calculation = result.get("result", {}).get("calculation") or {}
                if calculation.get("success"):
                    st.success(f"Calculation result: {calculation.get('answer')}")
                else:
                    st.error(calculation.get("error", "Calculation failed."))
        with right:
            st.markdown("### Run snapshot")
            st.metric("Agent steps", len(activity))
            st.metric("Retrieved papers", len(papers))
            st.metric("Incomplete sources", validation.get("invalid_count", 0))
        if papers:
            st.markdown("### Recently retrieved papers")
            for index, paper in enumerate(papers[:3], start=1):
                render_paper_card(paper, index)
    else:
        st.info("No research run yet. Open **New Research** to start your first task.")
        st.markdown(
            """<div class="rp-history-card">
            <div class="rp-paper-title">Start with a research topic</div>
            <div class="rp-muted">Search academic literature, inspect citations, compare papers
            and review research gaps using your local ReAct agent.</div></div>""",
            unsafe_allow_html=True
        )


# ==================================================
# PAGE 2: NEW RESEARCH
# ==================================================

elif page == "New Research":

    page_hero("RESEARCH WORKBENCH", "Start a New Research Run",
              "Ask a research question or enter a mathematical expression for the local agent.")

    paper_limit = st.selectbox(
        "Number of papers",
        [3, 5, 10, 15, 20],
        index=1
    )

    query = st.text_input(
        "Research Topic or Math Expression",
        placeholder="e.g. Generative AI in Education OR 25 * 4 + 10"
    )

    if PUBLIC_DEMO_MODE:
      st.info(
          "Live AI execution is disabled in this public demonstration. "
          "Please use the local application for Granite/Ollama execution."
        )

    if st.button(
       "🚀 Start Research",
       type="primary",
       disabled=PUBLIC_DEMO_MODE
    ):

        if not query.strip():

            st.warning(
                "Please enter a research topic or math expression."
            )

        else:

            with st.spinner(
                "ResearchPilot is processing your request..."
            ):

                try:

                    agent = ResearchAgent()

                    # Preserve built-in planner decisions.
                    original_plan = agent.planner.plan

                    # Apply selected paper limit only to paper searches.
                    def plan_with_paper_limit(task):

                        planned = original_plan(task)

                        if planned.get("action") == "search_papers":

                            planned.setdefault(
                                "parameters", {}
                            )["limit"] = paper_limit

                        return planned

                    agent.planner.plan = plan_with_paper_limit

                    # Run agent.
                    new_result = agent.run(query.strip())

                    # Store result in session state.
                    st.session_state.research_result = new_result
                    st.session_state.research_query = query.strip()

                    # Save result to SQLite history.
                    try:

                        saved_id = save_research(
                            query.strip(),
                            new_result
                        )

                        st.success(
                            f"Task completed and saved! "
                            f"Record ID: {saved_id}"
                        )

                    except Exception as error:

                        st.warning(
                            "Task completed, but saving failed: "
                            + str(error)
                        )

                except Exception as error:

                    st.error(
                        f"Research execution failed: {error}"
                    )

    # Display latest research result.
    if st.session_state.research_result:

        current = st.session_state.research_result

        current_data = current.get("result") or {}

        current_papers = (
            current_data.get("papers", []) or []
        )

        current_calculation = current_data.get("calculation")

        current_reflection = (
            current.get("reflection") or {}
        )

        current_validation = (
            current.get("validation") or {}
        )

        st.divider()

        st.subheader("📊 Research Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Papers Found",
            len(current_papers)
        )

        c2.metric(
            "Retries",
            current.get("retries", 0)
        )

        c3.metric(
            "Status",
            "Success" if current.get("success")
            else "Needs Review"
        )

        # Reflection result.
        if current_reflection.get("passed"):

            st.success(
                current_reflection.get(
                    "message",
                    "Reflection passed."
                )
            )

        else:

            st.warning(
                current_reflection.get(
                    "message",
                    "Reflection needs review."
                )
            )

        for issue in current_reflection.get("issues", []):

            st.write("⚠️", issue)

        # Math calculation result.
        if current_calculation:

            st.subheader("🧮 Math Calculation")

            if current_calculation.get("success"):

                st.success(
                    f"Answer: {current_calculation.get('answer')}"
                )

                st.write(
                    "Expression:",
                    current_calculation.get("expression")
                )

            else:

                st.error(
                    current_calculation.get(
                        "error",
                        "Calculation failed."
                    )
                )

        # Source validation for paper search.
        if current_validation:

            st.subheader("Source Validation")

            x, y = st.columns(2)

            x.metric(
                "Valid Sources",
                current_validation.get("valid_count", 0)
            )

            y.metric(
                "Incomplete Sources",
                current_validation.get("invalid_count", 0)
            )

        # Retrieved academic papers.
        if current_papers:

            st.subheader("📚 Retrieved Papers")

            for i, paper in enumerate(
                current_papers,
                start=1
            ):

                render_paper_card(paper, i)

        elif not current_calculation:

            st.info(
                "No papers were returned for this research task."
            )


# ==================================================
# PAGE 3: RESEARCH EXPLORER
# ==================================================

elif page == "Research Explorer":

    page_hero("LITERATURE LIBRARY", "Research Explorer",
              "Filter, sort and inspect the papers retrieved by your latest research run.")

    if not papers:

        st.info("Run a research task first.")

    else:

        df = pd.DataFrame(papers).copy()

        # Prepare author names.
        if "authors" in df.columns:

            df["authors_display"] = df["authors"].apply(
                lambda x: ", ".join(x)
                if isinstance(x, list)
                else str(x or "")
            )

        else:

            df["authors_display"] = ""

        # Prepare numeric columns.
        if "year" not in df.columns:
            df["year"] = None

        if "citations" not in df.columns:
            df["citations"] = 0

        if "title" not in df.columns:
            df["title"] = ""

        df["year"] = pd.to_numeric(
            df["year"],
            errors="coerce"
        )

        df["citations"] = pd.to_numeric(
            df["citations"],
            errors="coerce"
        ).fillna(0)

        st.write(
            "**Current Research Topic:**",
            st.session_state.research_query
        )

        search_text = st.text_input(
            "🔎 Search title or author",
            placeholder="Enter paper title or author..."
        )

        available_years = sorted(
            [
                int(year)
                for year in df["year"].dropna().unique()
            ],
            reverse=True
        )

        selected_years = st.multiselect(
            "Filter by publication year",
            options=available_years,
            default=available_years
        )

        sort_option = st.selectbox(
            "Sort papers",
            [
                "Most cited",
                "Newest first",
                "Oldest first",
                "Title A-Z"
            ]
        )

        filtered_df = df.copy()

        # Text search.
        if search_text.strip():

            mask = (
                filtered_df["title"].fillna("").str.contains(
                    search_text,
                    case=False,
                    na=False
                )
                |
                filtered_df["authors_display"].str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            )

            filtered_df = filtered_df[mask]

        # Year filter.
        if selected_years:

            filtered_df = filtered_df[
                filtered_df["year"].isin(selected_years)
            ]

        else:

            filtered_df = filtered_df.iloc[0:0]

        # Sorting.
        if sort_option == "Most cited":

            filtered_df = filtered_df.sort_values(
                "citations",
                ascending=False
            )

        elif sort_option == "Newest first":

            filtered_df = filtered_df.sort_values(
                "year",
                ascending=False,
                na_position="last"
            )

        elif sort_option == "Oldest first":

            filtered_df = filtered_df.sort_values(
                "year",
                ascending=True,
                na_position="last"
            )

        elif sort_option == "Title A-Z":

            filtered_df = filtered_df.sort_values(
                "title",
                ascending=True
            )

        st.divider()

        st.metric(
            "Papers Matching Filters",
            len(filtered_df)
        )

        display_columns = [
            column
            for column in [
                "title",
                "authors_display",
                "year",
                "citations",
                "doi"
            ]
            if column in filtered_df.columns
        ]

        if filtered_df.empty:
            st.info("No papers match the selected filters.")
        else:
            st.markdown("### Paper collection")
            for index, paper in enumerate(filtered_df.to_dict("records"), start=1):
                render_paper_card(paper, index)


        # Citation Analysis
        st.divider()
        st.subheader("Citation Analysis")

        citation_stats = analyze_citations(papers)

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Citations",
            citation_stats["total_citations"]
        )

        c2.metric(
            "Average Citations",
            citation_stats["average_citations"]
        )

        c3.metric(
            "Highest Citations",
            citation_stats["highest_citations"]
        )

        st.caption(
            f"Analyzed {citation_stats['total_papers']} papers."
        )


        st.subheader("📄 Paper Details")

        for index, paper in enumerate(
            filtered_df.to_dict("records"),
            start=1
        ):

            with st.expander(
                f"{index}. {paper.get('title', 'Untitled')}"
            ):
               st.text(format_paper_details(paper))


        csv_data = filtered_df[display_columns].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download Filtered Papers CSV",
            data=csv_data,
            file_name="research_explorer_results.csv",
            mime="text/csv"
        )

        # Research Paper Comparison
        st.divider()
        st.subheader("📊 Research Paper Comparison")

        paper_titles = filtered_df["title"].dropna().tolist()

        selected_papers = st.multiselect(
            "Select 2 to 5 papers to compare",
            options=paper_titles,
            max_selections=5,
            key="paper_comparison"
        )

        if len(selected_papers) >= 2:

            comparison_df = filtered_df[
                filtered_df["title"].isin(selected_papers)
            ].copy()

            selected_records = comparison_df.to_dict("records")
            st.markdown("### 🔍 Abstract Inspection")

            for paper in selected_records:

                with st.expander(
                    paper.get("title", "Untitled")
                ):

                    abstract = paper.get("abstract", "")

                    st.write(
                        f"Abstract Length: {len(abstract)} characters"
                    )

                    if len(abstract.strip()) > 100:
                        st.write(abstract)
                    else:
                        st.warning(
                            "Abstract is missing or too short "
                            "for reliable comparison."
                        )

            # Basic comparison
            st.markdown("### 📋 Basic Paper Comparison")

            comparison_columns = [
                "title",
                "authors_display",
                "year",
                "citations",
                "doi"
            ]

            comparison_columns = [
                column
                for column in comparison_columns
                if column in comparison_df.columns
            ]

            st.dataframe(
                comparison_df[comparison_columns],
                width="stretch",
                hide_index=True
            )

         # Detailed comparison
            st.markdown("### 🔬 Detailed Research Comparison")

            detailed_results = compare_papers(
                selected_records
            )

            detailed_df = pd.DataFrame(
                detailed_results
            )

            if not detailed_df.empty:

                comparison_view = detailed_df.set_index(
                    "Paper Title"
                ).T

                st.dataframe(
                    comparison_view,
                    width="stretch",
                    height=450
                )
             # Download detailed comparison
                comparison_csv = comparison_view.to_csv().encode(
                    "utf-8-sig"
                )

                st.download_button(
                    label="⬇️ Download Detailed Comparison CSV",
                    data=comparison_csv,
                    file_name="research_paper_comparison.csv",
                    mime="text/csv",
                    key="download_paper_comparison"
                )

            st.caption(
                "Detailed comparison is extracted from paper abstracts. "
                "Information not available in an abstract is marked accordingly."
            )

# ==================================================
# PAGE: RESEARCH GAP ANALYSIS
# ==================================================

elif page == "Research Gap Analysis":

    st.header("🔍 Research Gap Analysis")

    st.caption(
        "Identify preliminary research gaps and future research "
        "directions from retrieved academic papers."
    )

    if not papers:

        st.info(
            "No research papers available. "
            "Please run a research task first."
        )

    else:

        gap_analysis = analyze_research_gaps(papers)

        category_analysis = identify_gap_categories(papers)

        opportunity_scores = calculate_opportunity_scores(
            category_analysis
        )

        # 1. Identified Research Gaps
        st.divider()

        st.subheader("Identified Research Gaps")

        for i, gap in enumerate(
            gap_analysis["research_gaps"], start=1
        ):
            st.warning(f"{i}. {gap}")

        # 2. Supporting Evidence
        st.divider()

        st.subheader("Supporting Evidence")

        if gap_analysis["evidence"]:

            for item in gap_analysis["evidence"]:

                with st.expander(item["paper"]):

                    st.write("**Mentioned limitations:**")

                    for limitation in item["mentioned_areas"]:
                        st.write(f"- {limitation}")

        else:

            st.info(
                "No explicit limitation phrases were detected "
                "in the available abstracts."
            )

        # 3. Research Gap Categories
        st.divider()

        st.subheader("📊 Research Gap Categories")

        category_counts = {
            category: details["paper_count"]
            for category, details in category_analysis.items()
        }

        st.bar_chart(category_counts)

        for category, details in category_analysis.items():

            with st.expander(
                f"{category} ({details['paper_count']} papers)"
            ):

                if details["evidence"]:

                    for item in details["evidence"]:

                        st.write(f"**Paper:** {item['paper']}")

                        st.write(
                            "**Matched keywords:** "
                            + ", ".join(item["keywords"])
                        )

                else:

                    st.info(
                        "No matching keywords detected in available abstracts."
                    )

        # 4. Research Opportunity Scores
        st.divider()

        st.subheader("🎯 Research Opportunity Scores")

        score_columns = st.columns(2)

        for index, (category, details) in enumerate(
            opportunity_scores.items()
        ):

            with score_columns[index % 2]:

                st.metric(
                    label=category,
                    value=f"{details['score']}/100",
                    delta=f"{details['level']} Opportunity"
                )

                st.caption(details["reason"])

        # 5. Opportunity Score Comparison
        st.subheader("📈 Opportunity Score Comparison")

        score_chart_data = {
            category: details["score"]
            for category, details in opportunity_scores.items()
        }

        st.bar_chart(score_chart_data)

        # 6. Future Research Directions
        st.divider()

        st.subheader("Future Research Directions")

        for i, direction in enumerate(
            gap_analysis["future_directions"], start=1
        ):
            st.write(f"**{i}.** {direction}")

        st.divider()

        st.caption(
            "Note: This is a preliminary, keyword-based analysis "
            "of available abstracts. Opportunity scores are heuristic "
            "indicators, not validated measures of research novelty. "
            "Full-text review and manual verification are required."
        )


# ==================================================
# PAGE 4: AGENT ACTIVITY
# ==================================================

elif page == "Agent Activity":

    page_hero("LIVE EXECUTION TRACE", "Agent Activity",
              "Follow how the ReAct agent plans, uses tools, observes results and reflects.")

    if not activity:
        st.info("No agent activity available. Run a research task to populate this timeline.")
    else:
        st.markdown(f"**{len(activity)} execution events recorded**")
        st.caption("Select any event to expand its details; select it again to collapse.")

        for index, item in enumerate(activity, start=1):
            event_type = item.get("type", "Activity")
            step = item.get("step", index)
            message = str(item.get("message", "No details available."))
            label = activity_label(event_type)

            with st.expander(
                f"STEP {step}  ·  {label}",
                expanded=False
            ):
                st.markdown(
                    f"""<div class="rp-timeline-card" style="margin:.2rem 0">
                    <div class="rp-paper-meta">Execution event {index}</div>
                    <div style="color:#e8eefb;line-height:1.75;white-space:pre-wrap">{html.escape(message)}</div>
                    </div>""",
                    unsafe_allow_html=True
                )


# ==================================================
# PAGE 5: REFLECTION MONITOR
# ==================================================

elif page == "Reflection Monitor":

    page_hero("QUALITY CONTROL", "Reflection & Source Monitor",
              "Review the agent's self-check results and source validation details.")

    if not result:
        st.info("Run a research task first.")
    else:
        passed = bool(reflection.get("passed"))
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric("Reflection", "Passed" if passed else "Needs review")
        metric_col2.metric("Valid sources", validation.get("valid_count", 0))
        metric_col3.metric("Incomplete sources", validation.get("invalid_count", 0))

        if passed:
            st.success(reflection.get("message", "Reflection passed."))
        else:
            st.warning(reflection.get("message", "Reflection identified issues."))

        st.markdown("### Reflection findings")
        issues = reflection.get("issues", [])
        if issues:
            for issue in issues:
                st.warning(issue)
        else:
            st.markdown(
                """<div class="rp-history-card">
                <div class="rp-paper-title">✓ No reflection issues detected</div>
                <div class="rp-muted">The current result did not report any issues.</div>
                </div>""",
                unsafe_allow_html=True
            )

        st.divider()
        if validation:
            st.markdown("### Source validation")
            valid_count = validation.get("valid_count", 0)
            invalid_count = validation.get("invalid_count", 0)
            total_sources = valid_count + invalid_count
            if total_sources:
                st.progress(min(valid_count / total_sources, 1.0),
                            text=f"{valid_count} valid out of {total_sources} checked sources")
            invalid_sources = validation.get("invalid_sources", [])
            if invalid_sources:
                for item in invalid_sources:
                    paper = item.get("paper", {})
                    with st.expander(paper.get("title", "Incomplete source")):
                        for issue in item.get("issues", []):
                            st.write("⚠️", issue)
            else:
                st.success("No incomplete sources found.")
        else:
            st.info("Source validation is not applicable to this task.")


# ==================================================
# PAGE 6: RESEARCH REPORTS / HISTORY
# ==================================================

elif page == "Research Reports":

    page_hero("RESEARCH ARCHIVE", "Reports & Research History",
              "Browse saved runs, inspect results and export research reports.")

    try:

        history = get_research_history()

        if not history:

            st.info(
                "No saved research history available."
            )

        else:

            history_df = pd.DataFrame(
                history,
                columns=[
                    "ID",
                    "Topic",
                    "Papers",
                    "Success",
                    "Retries",
                    "Reflection",
                    "Created At"
                ]
            )

            st.markdown("### Saved research records")

            # Full history table with a coordinated dark theme.
            display_history_df = history_df.copy()
            if "Success" in display_history_df.columns:
                display_history_df["Success"] = display_history_df["Success"].apply(
                    lambda value: "✓ Success" if bool(value) else "Needs review"
                )
            if "Reflection" in display_history_df.columns:
                display_history_df["Reflection"] = display_history_df["Reflection"].apply(
                    lambda value: "✓ Passed" if bool(value) else "Review"
                )

            history_styler = (
                display_history_df.style
                .set_properties(**{
                    "background-color": "#111c30",
                    "color": "#e8eefb",
                    "border-color": "#34445f",
                    "padding": "10px 12px",
                    "font-size": "13px"
                })
                .set_table_styles([
                    {
                        "selector": "th",
                        "props": [
                            ("background-color", "#293b63"),
                            ("color", "#f7f8ff"),
                            ("font-weight", "700"),
                            ("border", "1px solid #405477"),
                            ("padding", "11px 12px")
                        ]
                    },
                    {
                        "selector": "td",
                        "props": [("border", "1px solid #2b3b55")]
                    },
                    {
                        "selector": "tbody tr:hover td",
                        "props": [("background-color", "#26365a")]
                    },
                    {
                        "selector": "table",
                        "props": [
                            ("border-collapse", "separate"),
                            ("border-spacing", "0"),
                            ("border-radius", "12px"),
                            ("overflow", "hidden")
                        ]
                    }
                ])
            )
            st.dataframe(
                history_styler,
                width="stretch",
                hide_index=True
            )

            total_records = len(history_df)
            successful_records = int(history_df["Success"].fillna(False).astype(bool).sum())
            archive_col1, archive_col2, archive_col3 = st.columns(3)
            archive_col1.metric("Total saved runs", total_records)
            archive_col2.metric("Successful runs", successful_records)
            archive_col3.metric("Runs needing review", total_records - successful_records)

            for row in history:
                record_id, topic, paper_count, success, retries, reflection_flag, created_at = row
                status_label = "✓ Successful" if bool(success) else "⚠ Needs review"
                status_color = "#6ee7b7" if bool(success) else "#fbbf24"
                st.markdown(
                    f"""<div class="rp-history-card">
                    <div class="rp-muted">RECORD #{html.escape(str(record_id))} · {html.escape(str(created_at))}</div>
                    <div class="rp-history-topic">{html.escape(str(topic))}</div>
                    <div style="margin-top:.45rem">
                    <span class="rp-chip">{html.escape(str(paper_count))} papers</span>
                    <span class="rp-chip">{html.escape(str(retries))} retries</span>
                    <span class="rp-chip" style="color:{status_color}">{status_label}</span>
                    </div></div>""",
                    unsafe_allow_html=True
                )

            st.divider()
            st.markdown("### Inspect and export a saved run")

            selected_id = st.selectbox(
                "Select Research Record",
                [row[0] for row in history]
            )

            saved_result = get_research_by_id(
                selected_id
            )

            if saved_result:

                saved_data = (
                    saved_result.get("result") or {}
                )

                saved_papers = (
                    saved_data.get("papers", []) or []
                )

                saved_calculation = (
                    saved_data.get("calculation")
                )

                saved_reflection = (
                    saved_result.get("reflection") or {}
                )

                saved_validation = (
                    saved_result.get("validation") or {}
                )

                st.metric(
                    "Papers Found",
                    len(saved_papers)
                )

                if saved_result.get("success"):

                    st.success("Task Status: Success")

                else:

                    st.warning("Task Status: Needs Review")

                st.subheader("Reflection")

                st.write(
                    saved_reflection.get(
                        "message",
                        "Unavailable"
                    )
                )

                # Saved math calculation.
                if saved_calculation:

                    st.subheader("Saved Math Calculation")

                    if saved_calculation.get("success"):

                        st.success(
                            f"Answer: "
                            f"{saved_calculation.get('answer')}"
                        )

                        st.write(
                            "Expression:",
                            saved_calculation.get("expression")
                        )

                    else:

                        st.error(
                            saved_calculation.get(
                                "error",
                                "Calculation failed."
                            )
                        )

                # Saved source validation.
                if saved_validation:

                    st.subheader("Source Validation")

                    a, b = st.columns(2)

                    a.metric(
                        "Valid Sources",
                        saved_validation.get("valid_count", 0)
                    )

                    b.metric(
                        "Incomplete Sources",
                        saved_validation.get("invalid_count", 0)
                    )

                # Saved papers.
                if saved_papers:

                    st.subheader("Saved Papers")

                    for i, paper in enumerate(
                        saved_papers,
                        start=1
                    ):

                        render_paper_card(paper, i)

                # Download saved JSON.
                st.download_button(
                    "⬇️ Download Saved Research JSON",
                    data=json.dumps(
                        saved_result,
                        indent=2,
                        ensure_ascii=False
                    ),
                    file_name=f"research_record_{selected_id}.json",
                    mime="application/json"
                )

                # Generate PDF report.
                selected_topic = next(
                    (
                        row[1]
                        for row in history
                        if row[0] == selected_id
                    ),
                    "Research Report"
                )

                pdf_data = generate_pdf_report(
                    selected_topic,
                    saved_result
                )

                st.download_button(
                    label="📄 Download Research Report PDF",
                    data=pdf_data,
                    file_name=(
                        f"ResearchPilot_Report_{selected_id}.pdf"
                    ),
                    mime="application/pdf"
                )

    except Exception as error:

        st.error(
            f"Could not load research history: {error}"
        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    """<div style="text-align:center;padding:1rem 0 .3rem;color:#8292ab;font-size:.78rem">
    ResearchPilot AI · Custom ReAct Agent · Self-Reflection · Source Validation · Error Recovery
    </div>""",
    unsafe_allow_html=True
)
