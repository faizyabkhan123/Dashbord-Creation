"""
Chesterfield County — Records Management Intelligence Dashboard
Streamlit + Plotly interactive dashboard with cross-chart filtering
Run: streamlit run records_dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Chesterfield County — RM Dashboard",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700&family=DM+Mono:wght@400;500&family=DM+Serif+Display:ital@0;1&display=swap');

html, body, [class*="css"] { font-family: 'Syne', sans-serif; }

.main { background: #f5f2ec; }

/* Masthead */
.masthead {
    background: #0f0e0c;
    color: #f5f2ec;
    padding: 2rem 2.5rem;
    border-radius: 8px;
    margin-bottom: 1.5rem;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}
.masthead-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.2rem;
    line-height: 1.1;
    margin: 0;
}
.masthead-title span { color: #c84b2f; font-style: italic; }
.masthead-sub {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #888780;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}
.masthead-meta {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #888780;
    text-align: right;
    line-height: 1.8;
}

/* KPI Cards */
.kpi-card {
    background: white;
    border: 1px solid rgba(15,14,12,0.1);
    border-radius: 8px;
    padding: 1.1rem 1.2rem;
    height: 100%;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.kpi-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b6760;
    margin-bottom: 6px;
}
.kpi-value {
    font-family: 'DM Serif Display', serif;
    font-size: 2rem;
    line-height: 1;
    margin-bottom: 4px;
}
.kpi-sub {
    font-size: 0.68rem;
    color: #9b9891;
    font-family: 'DM Mono', monospace;
}
.danger { color: #c84b2f; }
.warn   { color: #d97706; }
.info   { color: #2a5f8f; }
.success{ color: #2e7d52; }
.purple { color: #7b5ea7; }

/* Section headers */
.section-head {
    display: flex;
    align-items: baseline;
    gap: 0.75rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(15,14,12,0.1);
    margin-bottom: 1rem;
    margin-top: 1.5rem;
}
.section-num {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    color: #9b9891;
}
.section-title {
    font-size: 0.95rem;
    font-weight: 600;
    color: #0f0e0c;
}
.section-desc {
    font-size: 0.65rem;
    color: #9b9891;
    margin-left: auto;
    font-family: 'DM Mono', monospace;
}

/* Interaction banner */
.interaction-banner {
    background: #eef5fb;
    border: 1px solid #2a5f8f33;
    border-left: 3px solid #2a5f8f;
    border-radius: 6px;
    padding: 0.6rem 1rem;
    font-size: 0.72rem;
    color: #2a5f8f;
    margin-bottom: 1rem;
    font-family: 'DM Mono', monospace;
}

/* Rec cards */
.rec-card {
    background: #f5f2ec;
    border: 1px solid rgba(15,14,12,0.1);
    border-radius: 6px;
    padding: 0.9rem;
    margin-bottom: 0.6rem;
}
.rec-badge {
    font-family: 'DM Mono', monospace;
    font-size: 0.6rem;
    padding: 2px 8px;
    border-radius: 100px;
    display: inline-block;
    margin-bottom: 5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.rec-p1 { background: #fef2f0; color: #c84b2f; }
.rec-p2 { background: #fef9ee; color: #d97706; }
.rec-p3 { background: #f0f7f4; color: #2e7d52; }
.rec-title { font-weight: 600; font-size: 0.8rem; margin-bottom: 4px; }
.rec-body  { font-size: 0.72rem; color: #6b6760; line-height: 1.5; }
.quick-win { background: #0f0e0c; color: #f5f2ec; font-family:'DM Mono',monospace;
             font-size:0.6rem; padding:2px 7px; border-radius:100px; margin-left:5px; }

/* Footer */
.dash-footer {
    margin-top: 2rem; padding-top: 1rem;
    border-top: 1px solid rgba(15,14,12,0.1);
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem; color: #9b9891;
    display: flex; justify-content: space-between;
}

/* Sidebar */
section[data-testid="stSidebar"] { background: #0f0e0c; }
section[data-testid="stSidebar"] * { color: #f5f2ec !important; }
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stMultiSelect label { color: #888780 !important; font-family:'DM Mono',monospace; font-size:0.7rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  DATA DEFINITIONS
# ─────────────────────────────────────────────

@st.cache_data
def load_dept_data():
    return pd.DataFrame({
        "Department": [
            "Commonwealth Atty","Community Corrections","Police","Utilities",
            "Accounting","Environmental Eng","Health Dept","Mental Health",
            "Emergency Comm","Social Services","Human Resources","General Services",
            "Treasurer","Libraries","Treatment Courts","Juvenile Justice",
            "Parks & Recreation","Sheriff","Planning","Fire-EMS",
            "Building Inspection","Procurement","Risk Management","Budget & Mgmt",
            "Internal Audit","IT (IST)","Board of Supervisors","Community Enhancement",
            "County Attorney","Transportation",
        ],
        "HC_pct":    [99,100,100,50,80,100,70,1,50,30,90,10,99,95,95,80,60,60,5,10,10,1,1,10,0,20,25,10,10,5],
        "Elec_pct":  [1,0,100,100,100,100,30,99,50,70,10,90,1,5,5,20,40,40,95,90,90,99,99,90,100,80,100,90,90,100],
        "VRC_boxes": [1762,939,3682,2709,1325,744,2106,4844,402,1707,457,1232,985,91,0,155,213,1212,1712,590,513,579,729,83,80,84,478,2,973,338],
        "Local_boxes":[180,300,50,19,30,36,24,24,150,36,6,78,15,11,15,24,0,75,0,4,24,1,0,5,0,1,1,4,1000,112],
        "FTE_RM":    [0.5,0.3,1.0,2.5,1.0,0.5,0.3,3.5,0.3,1.0,4.0,4.0,0.3,0.3,0.1,0.3,0.3,0.3,2.0,3.5,0.3,0.5,0.5,0.3,0.3,0.3,0.1,0.1,0.3,1.0],
        "Duplication":[False,False,True,True,True,True,False,False,False,False,False,False,False,False,False,False,False,True,False,False,False,False,False,False,False,False,True,False,False,False],
        "eRecord_sched":[False,False,False,False,False,False,False,False,False,False,False,False,False,False,False,False,False,False,True,False,False,False,False,False,True,False,False,False,False,False],
        "RM3_compliant":[False,True,True,True,True,False,True,True,False,True,True,True,True,True,False,True,True,True,True,True,True,True,False,True,False,True,True,False,True,True],
        "Annual_VRC_cost":[2838,0,4215,647,1400,0,1230,5300,0,1640,0,0,1100,0,0,0,0,1222,0,1068,0,1186,713,0,1668,0,1320,0,0,0],
        "Risk_score": [9,8,9,7,8,7,6,5,7,6,7,6,7,7,6,5,5,5,3,5,5,4,4,3,2,3,4,4,4,4],
        "Retention_schedules":[5,3,3,4,2,2,0,0,0,0,48,3,0,0,0,2,0,60,11,1.5,4,1,40,2,3,0,0,0,0,0],
        "Boxes_generated_mo":[15,8,8,19,30,6,2,4,3,3,0.3,1,3,0.3,0.3,1,0.3,6,0.3,1,2,0.3,0.3,0.3,0.3,0.3,0.3,0.3,0.3,0.3],
        "Region":    ["Legal","Operations","Public Safety","Utilities","Finance","Engineering","Health","Health","Public Safety","Social","Admin","Admin","Finance","Community","Legal","Social","Community","Public Safety","Planning","Public Safety","Dev Control","Finance","Admin","Finance","Admin","Technology","Admin","Community","Legal","Infrastructure"],
    })

@st.cache_data
def load_vrc_cost_projection():
    years = list(range(2024, 2035))
    sq, ob, oa = [], [], []
    sq_c, ob_c, oa_c, ann = 0, 0, 0, 87000
    for i, yr in enumerate(years):
        if i > 0: ann *= 1.03
        sq_c += ann
        ob_c += (ann - 1300 if i < 16 else ann * 0.8)
        oa_c += (3_000_000 if i == 0 else ann * (0.6 if i < 5 else 0.2))
        sq.append(round(sq_c / 1000, 1))
        ob.append(round(ob_c / 1000, 1))
        oa.append(round(oa_c / 1000, 1))
    return pd.DataFrame({"Year": years, "Status Quo ($K)": sq,
                         "Option B — Intern ($K)": ob, "Option A — Vendor ($K)": oa})

@st.cache_data
def load_recommendations():
    return pd.DataFrame([
        # P1
        {"Priority":1,"Group":"Oversight & Leadership","Title":"Enhance RM Officer Roles","Body":"Define, expand and document responsibilities — goals, metrics, training, waiver adjudication, audit support, departmental consultation.","Quick_win":False,"Impact":1,"Ease":1,"Obs_addressed":10},
        {"Priority":1,"Group":"Reduce Hardcopy","Title":"Investigate Duplicate Records","Body":"Assess dept-specific duplicate rationale. Priority: Accounting, Environmental Engineering, Juvenile Justice, Police, Utilities.","Quick_win":False,"Impact":1,"Ease":2,"Obs_addressed":8},
        {"Priority":1,"Group":"Improve eRM","Title":"Enhance County-wide eRM Policy","Body":"Update Policy #7-12 with eRecord rules: ID, retention scheduling, destruction, format standards, folder/file naming.","Quick_win":False,"Impact":1,"Ease":2,"Obs_addressed":9},
        {"Priority":1,"Group":"Oversight & Leadership","Title":"Conduct Audits & Provide Support","Body":"Internal Audit to assess all depts on RM compliance. IST to support remediation. Priority: Accounting, Commonwealth Atty, Utilities.","Quick_win":False,"Impact":1,"Ease":3,"Obs_addressed":9},
        {"Priority":1,"Group":"LVA Compliance","Title":"Develop Records Locator Inventory","Body":"All departments complete LVA RM-20 Form for hardcopy + electronic. Required by LVA — reveals process gaps.","Quick_win":False,"Impact":1,"Ease":3,"Obs_addressed":7},
        # P2
        {"Priority":2,"Group":"Reduce Hardcopy","Title":"Exchange More Electronic Records","Body":"Work with external stakeholders to accept/send electronic records. Priority: Utilities, HR Management, General Services.","Quick_win":False,"Impact":1,"Ease":3,"Obs_addressed":6},
        {"Priority":2,"Group":"Improve eRM","Title":"Define RM Plans for SW Platforms","Body":"Dept-level plans for LaserFiche, SharePoint, Accela — tagging, retention, deletion. Enable auto-delete for high-volume records.","Quick_win":False,"Impact":1,"Ease":3,"Obs_addressed":8},
        {"Priority":2,"Group":"Improve eRM","Title":"Pursue Automated Retention & Destruction","Body":"Semi-automated retention scheduling + expired record deletion. Consider M365 G5 for auto-tagging and DRM tools.","Quick_win":False,"Impact":1,"Ease":3,"Obs_addressed":8},
        {"Priority":2,"Group":"Oversight & Leadership","Title":"Provide Training","Body":"Async online RM training via Learning & Perf. Center. Annual requirement for new hires. Priority: Accounting, Utilities, Commonwealth Atty.","Quick_win":False,"Impact":2,"Ease":2,"Obs_addressed":8},
        {"Priority":2,"Group":"Reduce Hardcopy","Title":"Investigate Wet Signature Requirements","Body":"Work with County Attorney — VA Code §42.1-86.01 permits digital substitution in most cases.","Quick_win":False,"Impact":2,"Ease":2,"Obs_addressed":5},
        {"Priority":2,"Group":"LVA Compliance","Title":"Manage LVA Retention Deviations","Body":"Formal process to adjudicate extension requests. Document decisions. Consider County Administrator sign-off.","Quick_win":False,"Impact":2,"Ease":2,"Obs_addressed":6},
        {"Priority":2,"Group":"Oversight & Leadership","Title":"Define and Track Metrics","Body":"VRC volumes, retrieval counts, local destruction counts, scanning time, RM direct costs. Publish dept scorecards.","Quick_win":False,"Impact":2,"Ease":3,"Obs_addressed":5},
        {"Priority":2,"Group":"Reduce Hardcopy","Title":"Review, Digitize & Destroy Hardcopy","Body":"County-wide effort. Priority: Community Corrections, Commonwealth Atty, Emergency Comm, Mental Health, Police, Utilities.","Quick_win":False,"Impact":2,"Ease":3,"Obs_addressed":7},
        {"Priority":2,"Group":"Oversight & Leadership","Title":"Control Off-site Storage Costs","Body":"New short-retention records stored locally. Boxes retrieved from VRC = scan and destroy. Records ≥15 yrs = digitize.","Quick_win":False,"Impact":3,"Ease":1,"Obs_addressed":8},
        {"Priority":2,"Group":"Oversight & Leadership","Title":"Enhanced Records Transfer Process","Body":"Enhanced instructions + FAQ for Record Administrators. Investigate self-service workflow app for VRC send/retrieve.","Quick_win":True,"Impact":3,"Ease":1,"Obs_addressed":5},
        {"Priority":2,"Group":"Reduce Hardcopy","Title":"Define Electronic Record Formats","Body":"Research PDF/A vs TIFF. Select and document preferred and acceptable formats. Publish direction to all departments.","Quick_win":True,"Impact":3,"Ease":1,"Obs_addressed":4},
        {"Priority":2,"Group":"LVA Compliance","Title":"Add Box# to LVA Destruction Workflow","Body":"Use existing free-text field in LVA RM-3 workflow to include barcode numbers for boxes being destroyed.","Quick_win":True,"Impact":3,"Ease":1,"Obs_addressed":3},
        # P3
        {"Priority":3,"Group":"Oversight & Leadership","Title":"Relocate RM Officer Authority","Body":"Move RM Officer from IST to County Administration level for stronger enforcement authority. Per LVA Section Manager guidance.","Quick_win":False,"Impact":3,"Ease":2,"Obs_addressed":5},
        {"Priority":3,"Group":"Oversight & Leadership","Title":"Conduct Awareness Campaign","Body":"County Administrator statement, RM compliance in performance reviews, dept scorecards, success story sharing.","Quick_win":False,"Impact":3,"Ease":2,"Obs_addressed":6},
    ])

df       = load_dept_data()
proj_df  = load_vrc_cost_projection()
rec_df   = load_recommendations()

COLORS = {
    "hardcopy":  "#c84b2f",
    "electronic":"#2a5f8f",
    "amber":     "#d97706",
    "green":     "#2e7d52",
    "purple":    "#7b5ea7",
    "ink":       "#0f0e0c",
    "p1":        "#c84b2f",
    "p2":        "#d97706",
    "p3":        "#2e7d52",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor ="rgba(0,0,0,0)",
    font=dict(family="Syne, sans-serif", color="#0f0e0c", size=11),
    margin=dict(l=8, r=8, t=36, b=8),
    hoverlabel=dict(bgcolor="white", font_size=11, font_family="DM Mono, monospace"),
)

# ─────────────────────────────────────────────
#  SIDEBAR — GLOBAL FILTERS (the "control" layer)
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:1.5rem 0 1rem;'>
      <p style='font-family:DM Mono,monospace;font-size:0.6rem;letter-spacing:0.12em;
                text-transform:uppercase;color:#888780;margin-bottom:0.3rem;'>
        CHESTERFIELD COUNTY
      </p>
      <p style='font-family:DM Serif Display,serif;font-size:1.3rem;
                color:#f5f2ec;line-height:1.1;margin:0;'>
        Records<br><em style='color:#c84b2f;'>Intelligence</em><br>Dashboard
      </p>
    </div>
    <hr style='border-color:#333330; margin:0.5rem 0 1.2rem;'>
    """, unsafe_allow_html=True)

    st.markdown("<p style='font-family:DM Mono,monospace;font-size:0.65rem;"
                "color:#888780;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.5rem;'>"
                "🎛️ Global Filters — affect all charts</p>", unsafe_allow_html=True)

    # Department region filter
    all_regions = sorted(df["Region"].unique())
    sel_regions = st.multiselect(
        "Filter by department group",
        options=all_regions,
        default=all_regions,
        help="Selecting specific groups will update every chart on the dashboard"
    )

    # Risk score filter
    risk_range = st.slider(
        "Minimum risk score",
        min_value=int(df["Risk_score"].min()),
        max_value=int(df["Risk_score"].max()),
        value=int(df["Risk_score"].min()),
        help="Filters departments by composite risk score — updates all storage and format charts"
    )

    # Hardcopy threshold
    hc_threshold = st.slider(
        "Show depts with HC% ≥",
        min_value=0, max_value=100, value=0, step=5,
        help="Only show departments meeting this hardcopy threshold"
    )

    st.markdown("<hr style='border-color:#333330; margin:1rem 0;'>", unsafe_allow_html=True)

    # Priority filter for recs
    st.markdown("<p style='font-family:DM Mono,monospace;font-size:0.65rem;"
                "color:#888780;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.5rem;'>"
                "📋 Recommendation Filters</p>", unsafe_allow_html=True)

    sel_priorities = st.multiselect(
        "Show priorities",
        options=[1, 2, 3],
        default=[1, 2, 3],
        format_func=lambda x: {1:"P1 — Act Now", 2:"P2 — Near-term", 3:"P3 — Strategic"}[x]
    )

    sel_groups = st.multiselect(
        "Show groups",
        options=sorted(rec_df["Group"].unique()),
        default=sorted(rec_df["Group"].unique())
    )

    st.markdown("<hr style='border-color:#333330; margin:1rem 0;'>", unsafe_allow_html=True)

    # VRC projection scenario
    st.markdown("<p style='font-family:DM Mono,monospace;font-size:0.65rem;"
                "color:#888780;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.5rem;'>"
                "💰 Cost Model</p>", unsafe_allow_html=True)

    inflation = st.slider("Annual cost inflation rate (%)",
                          min_value=1, max_value=8, value=3, step=1,
                          help="Adjusts the 10-year VRC cost projection — watch the Cost Projection chart update")

    base_cost = st.number_input("Base VRC annual cost ($K)",
                                min_value=50, max_value=200, value=87, step=5,
                                help="Change the baseline to see how cost scenarios shift")

    st.markdown("<hr style='border-color:#333330; margin:1rem 0;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-family:DM Mono,monospace;font-size:0.6rem;color:#555552;line-height:1.7;'>
      Source: IT Cadre Assessment<br>
      December 13, 2024<br>
      35 Departments · 86 pages<br>
      19 Recommendations
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  APPLY GLOBAL FILTERS
# ─────────────────────────────────────────────
filtered_df = df[
    (df["Region"].isin(sel_regions)) &
    (df["Risk_score"] >= risk_range) &
    (df["HC_pct"] >= hc_threshold)
].copy()

filtered_rec = rec_df[
    (rec_df["Priority"].isin(sel_priorities)) &
    (rec_df["Group"].isin(sel_groups))
].copy()

# ─────────────────────────────────────────────
#  MASTHEAD
# ─────────────────────────────────────────────
st.markdown("""
<div class="masthead">
  <div>
    <div class="masthead-sub">Chesterfield County, Virginia · Land Development · Phase II</div>
    <h1 class="masthead-title">Records Management <span>Intelligence Dashboard</span></h1>
  </div>
  <div class="masthead-meta">
    IT Cadre Assessment Report<br>
    December 13, 2024<br>
    35 Departments · 19 Recommendations
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  INTERACTION BANNER
# ─────────────────────────────────────────────
n_depts = len(filtered_df)
total_hc_boxes = int(filtered_df["VRC_boxes"].sum() + filtered_df["Local_boxes"].sum())
total_cost = int(filtered_df["Annual_VRC_cost"].sum())
n_recs = len(filtered_rec)

st.markdown(f"""
<div class="interaction-banner">
  ⚡ LIVE FILTERS ACTIVE — showing <strong>{n_depts}</strong> of 30 departments ·
  <strong>{total_hc_boxes:,}</strong> total boxes in scope ·
  <strong>${total_cost:,}</strong> annual VRC cost ·
  <strong>{n_recs}</strong> recommendations displayed —
  Use the sidebar filters to see how department selection cascades across all 7 sections below
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  KPI STRIP
# ─────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)

with k1:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Off-site boxes (VRC)</div>
        <div class="kpi-value danger">{filtered_df['VRC_boxes'].sum():,}</div>
        <div class="kpi-sub">Filtered: {n_depts} depts</div>
    </div>""", unsafe_allow_html=True)

with k2:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">On-site boxes</div>
        <div class="kpi-value warn">{filtered_df['Local_boxes'].sum():,}</div>
        <div class="kpi-sub">Across selected depts</div>
    </div>""", unsafe_allow_html=True)

with k3:
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Annual VRC cost</div>
        <div class="kpi-value danger">${total_cost:,}</div>
        <div class="kpi-sub">Filtered from $87K total</div>
    </div>""", unsafe_allow_html=True)

with k4:
    avg_hc = filtered_df["HC_pct"].mean() if n_depts > 0 else 0
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Avg hardcopy ratio</div>
        <div class="kpi-value info">{avg_hc:.0f}%</div>
        <div class="kpi-sub">Across selected depts</div>
    </div>""", unsafe_allow_html=True)

with k5:
    dup_count = int(filtered_df["Duplication"].sum())
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Duplicative depts</div>
        <div class="kpi-value danger">{dup_count}</div>
        <div class="kpi-sub">Both formats as official record</div>
    </div>""", unsafe_allow_html=True)

with k6:
    total_fte = filtered_df["FTE_RM"].sum()
    st.markdown(f"""<div class="kpi-card">
        <div class="kpi-label">Total RM FTE</div>
        <div class="kpi-value purple">{total_fte:.1f}</div>
        <div class="kpi-sub">Staff time on RM activities</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SECTION 1 — RECORD FORMATS
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">01</span>
    <span class="section-title">Hardcopy vs. Electronic Record Format Mix</span>
    <span class="section-desc">Sorted by hardcopy % · duplication flags overlay</span>
</div>""", unsafe_allow_html=True)

col_a, col_b = st.columns([2, 1])

with col_a:
    if n_depts == 0:
        st.info("No departments match current filters.")
    else:
        fmt_df = filtered_df.sort_values("HC_pct", ascending=True).copy()
        fmt_df["Dup_label"] = fmt_df["Duplication"].map({True:"⚠ Duplicative", False:""})

        fig_fmt = go.Figure()
        fig_fmt.add_trace(go.Bar(
            name="Hardcopy %", y=fmt_df["Department"], x=fmt_df["HC_pct"],
            orientation="h", marker_color=COLORS["hardcopy"], marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>Hardcopy: %{x}%<extra></extra>"
        ))
        fig_fmt.add_trace(go.Bar(
            name="Electronic %", y=fmt_df["Department"], x=fmt_df["Elec_pct"],
            orientation="h", marker_color=COLORS["electronic"], marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>Electronic: %{x}%<extra></extra>"
        ))
        # Mark duplicative depts
        dup_depts = fmt_df[fmt_df["Duplication"]]["Department"]
        for d in dup_depts:
            fig_fmt.add_annotation(
                y=d, x=205, text="⚠ DUP", showarrow=False,
                font=dict(size=9, color=COLORS["amber"], family="DM Mono, monospace"),
                xanchor="left"
            )

        fig_fmt.update_layout(
            **PLOTLY_LAYOUT, barmode="stack",
            height=max(320, n_depts * 22),
            title=dict(text="Format mix by department", font=dict(size=13)),
            xaxis=dict(title="% of records", gridcolor="rgba(0,0,0,0.07)", range=[0, 220]),
            yaxis=dict(gridcolor="rgba(0,0,0,0.0)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            showlegend=True,
        )
        st.plotly_chart(fig_fmt, use_container_width=True)

with col_b:
    # Format distribution donut
    majority_hc  = len(filtered_df[filtered_df["HC_pct"] >= 50])
    majority_el  = len(filtered_df[(filtered_df["HC_pct"] < 50) & ~filtered_df["Duplication"]])
    dupl_count   = len(filtered_df[filtered_df["Duplication"]])

    fig_donut = go.Figure(go.Pie(
        labels=["Majority Hardcopy", "Majority Electronic", "Duplicative"],
        values=[majority_hc, majority_el, dupl_count],
        hole=0.6,
        marker_colors=[COLORS["hardcopy"], COLORS["electronic"], COLORS["amber"]],
        textinfo="label+value",
        hovertemplate="<b>%{label}</b><br>%{value} departments<extra></extra>",
    ))
    fig_donut.update_layout(
        **PLOTLY_LAYOUT, height=240,
        title=dict(text="Format distribution", font=dict(size=13)),
        showlegend=False,
        annotations=[dict(text=f"{n_depts}<br>depts", x=0.5, y=0.5,
                          font_size=14, font_family="DM Serif Display, serif", showarrow=False)]
    )
    st.plotly_chart(fig_donut, use_container_width=True)

    # Duplication impact on cost
    st.markdown("""<div style='background:#fef9ee;border:1px solid #d97706;border-radius:6px;
                    padding:0.7rem;margin-top:0.5rem;'>
        <div style='font-family:DM Mono,monospace;font-size:0.65rem;color:#d97706;
                    letter-spacing:0.08em;text-transform:uppercase;margin-bottom:4px;'>
            ⚡ Duplication → cost impact</div>
        <div style='font-size:0.72rem;color:#6b6760;line-height:1.5;'>
            Departments keeping both HC + digital as official records generate 2× the storage cost
            and 2× the RM compliance burden. Each duplicative dept eliminated saves ~$1,200–4,000/yr.
        </div>
    </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SECTION 2 — STORAGE & COST
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">02</span>
    <span class="section-title">Storage Volume, Growth Rate & Off-site Cost</span>
    <span class="section-desc">VRC + on-site · interactive cost projection with sidebar controls</span>
</div>""", unsafe_allow_html=True)

col_c, col_d = st.columns(2)

with col_c:
    vrc_df = filtered_df.sort_values("VRC_boxes", ascending=True).tail(15)
    fig_vrc = go.Figure()
    fig_vrc.add_trace(go.Bar(
        name="Boxes at VRC", y=vrc_df["Department"], x=vrc_df["VRC_boxes"],
        orientation="h", marker_color=COLORS["electronic"],
        hovertemplate="<b>%{y}</b><br>VRC boxes: %{x:,}<extra></extra>"
    ))
    fig_vrc.add_trace(go.Bar(
        name="Local boxes", y=vrc_df["Department"], x=vrc_df["Local_boxes"],
        orientation="h", marker_color=COLORS["amber"],
        hovertemplate="<b>%{y}</b><br>Local boxes: %{x:,}<extra></extra>"
    ))
    fig_vrc.update_layout(
        **PLOTLY_LAYOUT, barmode="stack",
        height=max(300, len(vrc_df) * 24),
        title=dict(text="VRC + local storage by department", font=dict(size=13)),
        xaxis=dict(title="Number of boxes", gridcolor="rgba(0,0,0,0.07)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0.0)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_vrc, use_container_width=True)

with col_d:
    # Dynamic projection from sidebar controls
    yrs = list(range(2024, 2035))
    sq2, ob2, oa2 = [], [], []
    sc2 = sb2 = sa2 = 0
    ann2 = base_cost * 1000
    for i in range(11):
        if i > 0: ann2 *= (1 + inflation / 100)
        sc2 += ann2
        sb2 += (ann2 - 1300 if i < 16 else ann2 * 0.8)
        sa2 += (3_000_000 if i == 0 else ann2 * (0.6 if i < 5 else 0.2))
        sq2.append(round(sc2 / 1000, 1))
        ob2.append(round(sb2 / 1000, 1))
        oa2.append(round(sa2 / 1000, 1))

    fig_cost = go.Figure()
    fig_cost.add_trace(go.Scatter(
        x=yrs, y=sq2, name="Status Quo",
        line=dict(color=COLORS["hardcopy"], width=2.5),
        hovertemplate="Year %{x}<br>Status Quo: $%{y}K<extra></extra>"
    ))
    fig_cost.add_trace(go.Scatter(
        x=yrs, y=ob2, name="Option B (Intern)",
        line=dict(color=COLORS["amber"], width=2, dash="dash"),
        hovertemplate="Year %{x}<br>Option B: $%{y}K<extra></extra>"
    ))
    fig_cost.add_trace(go.Scatter(
        x=yrs, y=oa2, name="Option A (Vendor $3M)",
        line=dict(color=COLORS["green"], width=2.5),
        hovertemplate="Year %{x}<br>Option A: $%{y}K<extra></extra>"
    ))
    fig_cost.update_layout(
        **PLOTLY_LAYOUT, height=340,
        title=dict(text=f"10-yr VRC cost projection ({inflation}% inflation, ${base_cost}K base)",
                   font=dict(size=13)),
        xaxis=dict(title="Year", gridcolor="rgba(0,0,0,0.07)"),
        yaxis=dict(title="Cumulative cost ($K)", gridcolor="rgba(0,0,0,0.07)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_cost, use_container_width=True)

# Cost breakdown row
col_e, col_f, col_g = st.columns([1, 1, 1])

with col_e:
    fig_pie_cost = go.Figure(go.Pie(
        labels=["Storage $41K", "Transfer $14K", "Destruction $28K", "Other $4K"],
        values=[41, 14, 28, 4], hole=0.55,
        marker_colors=[COLORS["hardcopy"], COLORS["electronic"], COLORS["green"], COLORS["amber"]],
        hovertemplate="<b>%{label}</b><br>$%{value}K (%{percent})<extra></extra>",
    ))
    fig_pie_cost.update_layout(
        **PLOTLY_LAYOUT, height=230,
        title=dict(text="Annual VRC cost breakdown", font=dict(size=13)),
        showlegend=False,
        annotations=[dict(text="$87K", x=0.5, y=0.5,
                          font_size=14, font_family="DM Serif Display", showarrow=False)]
    )
    st.plotly_chart(fig_pie_cost, use_container_width=True)

with col_f:
    # Annual VRC cost by top departments
    cost_df = filtered_df[filtered_df["Annual_VRC_cost"] > 0].sort_values("Annual_VRC_cost", ascending=True)
    fig_cost_dept = go.Figure(go.Bar(
        y=cost_df["Department"], x=cost_df["Annual_VRC_cost"],
        orientation="h", marker_color=COLORS["hardcopy"],
        hovertemplate="<b>%{y}</b><br>Annual cost: $%{x:,}<extra></extra>"
    ))
    fig_cost_dept.update_layout(
        **PLOTLY_LAYOUT, height=230,
        title=dict(text="Annual VRC cost by dept", font=dict(size=13)),
        xaxis=dict(title="$ / year", gridcolor="rgba(0,0,0,0.07)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_cost_dept, use_container_width=True)

with col_g:
    # Boxes generated per month
    gen_df = filtered_df.sort_values("Boxes_generated_mo", ascending=True).tail(10)
    fig_gen = go.Figure(go.Bar(
        y=gen_df["Department"], x=gen_df["Boxes_generated_mo"],
        orientation="h", marker_color=COLORS["purple"],
        hovertemplate="<b>%{y}</b><br>%{x} boxes/month generated<extra></extra>"
    ))
    fig_gen.update_layout(
        **PLOTLY_LAYOUT, height=230,
        title=dict(text="Boxes generated per month", font=dict(size=13)),
        xaxis=dict(title="Boxes/month", gridcolor="rgba(0,0,0,0.07)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_gen, use_container_width=True)

# ─────────────────────────────────────────────
#  SECTION 3 — KEY OBSERVATIONS RADAR + HEATMAP
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">03</span>
    <span class="section-title">Key Reads & Observations — Systemic Issue Analysis</span>
    <span class="section-desc">Radar + compliance heatmap · linked to dept filters</span>
</div>""", unsafe_allow_html=True)

col_h, col_i = st.columns([1, 1.8])

with col_h:
    # Radar of observation categories
    obs_cats = ["Records<br>Identification", "Storage &<br>Retrieval",
                "Retention &<br>Destruction", "Records<br>Digitization"]
    # Scale observation counts by filtered depts
    scale = n_depts / 30 if n_depts > 0 else 0
    obs_vals = [round(18*scale,1), round(16*scale,1), round(22*scale,1), round(14*scale,1)]

    fig_radar = go.Figure(go.Scatterpolar(
        r=obs_vals + [obs_vals[0]],
        theta=obs_cats + [obs_cats[0]],
        fill="toself",
        fillcolor="rgba(200,75,47,0.12)",
        line=dict(color=COLORS["hardcopy"], width=2, dash="dot"),
        marker=dict(size=7, color=COLORS["hardcopy"]),
        hovertemplate="<b>%{theta}</b><br>Depts affected: %{r}<extra></extra>",
        name="Departments affected"
    ))
    fig_radar.update_layout(
        **PLOTLY_LAYOUT, height=320,
        title=dict(text="Observation impact by domain", font=dict(size=13)),
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 25], gridcolor="rgba(0,0,0,0.1)",
                            tickfont=dict(size=9)),
            angularaxis=dict(tickfont=dict(size=10))
        ),
        showlegend=False,
    )
    st.plotly_chart(fig_radar, use_container_width=True)

with col_i:
    # Compliance heatmap across key dimensions
    heat_df = filtered_df.sort_values("Risk_score", ascending=False).head(20)
    compliance_cols = ["eRecord_sched", "RM3_compliant", "Duplication"]
    col_labels = ["eRecord Schedule", "RM-3 Compliant", "No Duplication"]

    # Build matrix: 1 = good, 0 = bad
    matrix = []
    matrix.append(heat_df["eRecord_sched"].astype(int).tolist())
    matrix.append(heat_df["RM3_compliant"].astype(int).tolist())
    matrix.append((~heat_df["Duplication"]).astype(int).tolist())

    fig_heat = go.Figure(go.Heatmap(
        z=matrix,
        x=heat_df["Department"].tolist(),
        y=col_labels,
        colorscale=[[0, "#fef2f0"], [1, "#f0f7f4"]],
        showscale=False,
        text=[["✓" if v else "✗" for v in row] for row in matrix],
        texttemplate="%{text}",
        textfont=dict(size=11, family="DM Mono, monospace"),
        hovertemplate="<b>%{x}</b><br>%{y}: %{text}<extra></extra>",
        zmin=0, zmax=1,
    ))
    fig_heat.update_layout(
        **PLOTLY_LAYOUT, height=220,
        title=dict(text="Compliance heatmap — top 20 highest-risk depts", font=dict(size=13)),
        xaxis=dict(tickangle=-45, tickfont=dict(size=9)),
        yaxis=dict(tickfont=dict(size=10)),
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    # FTE allocation bar
    fte_df = filtered_df.sort_values("FTE_RM", ascending=False).head(12)
    fte_colors = [COLORS["purple"] if v >= 2 else "#b4b2a9" for v in fte_df["FTE_RM"]]
    fig_fte = go.Figure(go.Bar(
        x=fte_df["Department"], y=fte_df["FTE_RM"],
        marker_color=fte_colors, marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>RM FTE: %{y}<extra></extra>"
    ))
    fig_fte.add_hline(y=2, line_dash="dot", line_color=COLORS["purple"],
                      annotation_text="Digitization priority threshold",
                      annotation_font=dict(size=9, family="DM Mono, monospace"))
    fig_fte.update_layout(
        **PLOTLY_LAYOUT, height=200,
        title=dict(text="RM staff time (FTE) — high = digitization priority", font=dict(size=13)),
        xaxis=dict(tickangle=-45, tickfont=dict(size=9)),
        yaxis=dict(gridcolor="rgba(0,0,0,0.07)"),
    )
    st.plotly_chart(fig_fte, use_container_width=True)

# ─────────────────────────────────────────────
#  SECTION 4 — DEPARTMENT DEEP DIVE
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">04</span>
    <span class="section-title">Department Deep Dive — Risk Scatter & Retention Complexity</span>
    <span class="section-desc">Bubble chart links format mix → storage volume → FTE → risk</span>
</div>""", unsafe_allow_html=True)

col_j, col_k = st.columns(2)

with col_j:
    # Bubble: HC% vs VRC boxes, size=FTE, color=risk
    if n_depts == 0:
        st.info("No departments match filters.")
    else:
        risk_colors = filtered_df["Risk_score"].apply(
            lambda v: COLORS["hardcopy"] if v >= 8 else
                      COLORS["amber"] if v >= 6 else
                      COLORS["electronic"] if v >= 4 else COLORS["green"]
        )
        fig_bubble = go.Figure(go.Scatter(
            x=filtered_df["HC_pct"],
            y=filtered_df["VRC_boxes"],
            mode="markers+text",
            marker=dict(
                size=filtered_df["FTE_RM"] * 8 + 10,
                color=filtered_df["Risk_score"],
                colorscale=[[0,"#2e7d52"],[0.5,"#d97706"],[1,"#c84b2f"]],
                showscale=True,
                colorbar=dict(title="Risk", thickness=10, len=0.6),
                line=dict(width=1, color="white"),
            ),
            text=filtered_df["Department"].apply(lambda x: x[:12]),
            textposition="top center",
            textfont=dict(size=8, family="DM Mono, monospace"),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Hardcopy: %{x}%<br>"
                "VRC boxes: %{y:,}<br>"
                "<extra></extra>"
            ),
            customdata=filtered_df[["FTE_RM","Risk_score"]],
        ))
        fig_bubble.update_layout(
            **PLOTLY_LAYOUT, height=380,
            title=dict(text="HC% vs VRC volume — bubble size = FTE · color = risk score",
                       font=dict(size=13)),
            xaxis=dict(title="Hardcopy %", gridcolor="rgba(0,0,0,0.07)"),
            yaxis=dict(title="VRC boxes stored", gridcolor="rgba(0,0,0,0.07)"),
        )
        st.plotly_chart(fig_bubble, use_container_width=True)

with col_k:
    # Retention schedule complexity
    ret_df = filtered_df[filtered_df["Retention_schedules"] > 0].sort_values("Retention_schedules")
    if len(ret_df) == 0:
        st.info("No departments with reported retention schedules in current filter.")
    else:
        ret_colors = ret_df["Retention_schedules"].apply(
            lambda v: COLORS["hardcopy"] if v > 20 else
                      COLORS["amber"] if v > 5 else COLORS["electronic"]
        )
        fig_ret = go.Figure(go.Bar(
            y=ret_df["Department"], x=ret_df["Retention_schedules"],
            orientation="h", marker_color=ret_colors, marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>Schedule combinations: %{x}<extra></extra>"
        ))
        fig_ret.update_layout(
            **PLOTLY_LAYOUT, height=280,
            title=dict(text="Retention schedule complexity (LVA schedule × series combos)",
                       font=dict(size=13)),
            xaxis=dict(title="Combinations", gridcolor="rgba(0,0,0,0.07)"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig_ret, use_container_width=True)

    # Department full matrix table
    st.markdown("<div style='margin-top:0.5rem;'>", unsafe_allow_html=True)
    table_df = filtered_df[[
        "Department","HC_pct","VRC_boxes","Local_boxes","FTE_RM",
        "Duplication","eRecord_sched","RM3_compliant","Risk_score","Region"
    ]].sort_values("Risk_score", ascending=False).copy()

    table_df.columns = [
        "Department","HC %","VRC Boxes","Local Boxes","FTE",
        "Duplication","eRecord Sched.","RM-3 Compliant","Risk Score","Region"
    ]

    def color_risk(val):
        if val >= 8: return "background-color:#fef2f0;color:#c84b2f;font-weight:600"
        if val >= 6: return "background-color:#fef9ee;color:#d97706;font-weight:600"
        if val >= 4: return "background-color:#eef5fb;color:#2a5f8f"
        return "background-color:#f0f7f4;color:#2e7d52"

    def bool_fmt(val):
        return "✓" if val else "✗"

    styled = (table_df.style
              .map(color_risk, subset=["Risk Score"])
              .format({"HC %": "{}%", "VRC Boxes": "{:,}", "Local Boxes": "{:,}",
                       "FTE": "{:.1f}", "Duplication": bool_fmt,
                       "eRecord Sched.": bool_fmt, "RM-3 Compliant": bool_fmt}))
    st.dataframe(styled, use_container_width=True, height=240)

# ─────────────────────────────────────────────
#  SECTION 5 — STRATEGIC GOALS
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">05</span>
    <span class="section-title">Strategic Goals & Outcomes — Target: End of 2026</span>
    <span class="section-desc">Four pillars defined with County Leadership</span>
</div>""", unsafe_allow_html=True)

goals = [
    {
        "icon": "⚖️", "title": "Compliance & Leadership", "color": COLORS["hardcopy"],
        "items": ["Full LVA requirements compliance","RM leadership at authority level",
                  "Electronic RM rules defined & followed","Retention exceptions formally managed",
                  "Complete measurement data available"]
    },
    {
        "icon": "📄", "title": "Record Formats", "color": COLORS["electronic"],
        "items": ["Overall trend toward electronic records","No duplicate HC + digital (with exceptions)",
                  "Clear format standards (PDF/A, TIFF)","Wet signature policy clarified"]
    },
    {
        "icon": "💰", "title": "Cost Reduction", "color": COLORS["green"],
        "items": ["VRC cost growth rate trending lower","Off-site storage guidance implemented",
                  "15-year+ records digitized not stored","Scan-and-destroy on VRC retrieval"]
    },
    {
        "icon": "⚙️", "title": "Integration & Automation", "color": COLORS["amber"],
        "items": ["SW platform integration (RMS ↔ LaserFiche)","Automated retention schedule assignment",
                  "Automated expired record destruction","Legal hold tagging capability",
                  "M365 G5 auto-tagging leverage"]
    },
]

gcols = st.columns(4)
for i, (col, goal) in enumerate(zip(gcols, goals)):
    with col:
        items_html = "".join(
            f"<li style='padding:4px 0;border-bottom:1px solid rgba(0,0,0,0.05);'>"
            f"<span style='color:{goal['color']};'>→</span> {it}</li>"
            for it in goal["items"]
        )
        st.markdown(f"""
        <div style='background:white;border:1px solid rgba(0,0,0,0.08);border-top:3px solid {goal['color']};
                    border-radius:8px;padding:1rem;height:100%;box-shadow:0 1px 3px rgba(0,0,0,0.05);'>
          <div style='font-size:1.3rem;margin-bottom:6px;'>{goal['icon']}</div>
          <div style='font-weight:600;font-size:0.85rem;margin-bottom:8px;'>{goal['title']}</div>
          <ul style='list-style:none;padding:0;font-size:0.72rem;color:#6b6760;line-height:1.5;'>
            {items_html}
          </ul>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SECTION 6 — RECOMMENDATIONS
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">06</span>
    <span class="section-title">19 Prioritized Recommendations</span>
    <span class="section-desc">Impact × ease matrix · sidebar filters control which appear</span>
</div>""", unsafe_allow_html=True)

# Priority matrix bubble
fig_matrix = go.Figure()

p_styles = {1:{"color":COLORS["p1"],"name":"P1 — Act Now"},
            2:{"color":COLORS["p2"],"name":"P2 — Near-term"},
            3:{"color":COLORS["p3"],"name":"P3 — Strategic"}}

for p, style in p_styles.items():
    sub = filtered_rec[filtered_rec["Priority"] == p]
    if len(sub) == 0: continue
    fig_matrix.add_trace(go.Scatter(
    x=sub["Ease"],
    y=4 - sub["Impact"],
    mode="markers+text",
    name=style["name"],
    marker=dict(
        size=sub["Obs_addressed"] * 3.5 + 10,
        color=style["color"],
        opacity=0.75,
        line=dict(width=1.5, color="white")
    ),
    text=sub["Title"].apply(lambda t: t[:22]+"…" if len(t)>22 else t),
    textposition="top center",
    textfont=dict(size=8, family="DM Mono, monospace"),

    customdata=sub[["Obs_addressed", "Body"]],

    hovertemplate=(
        "<b>%{text}</b><br>"
        "Ease: %{x} (1=easy)<br>"
        "Impact: %{y}<br>"
        "Observations addressed: %{customdata[0]}<br>"
        "<extra></extra>"
    ),
))

fig_matrix.update_layout(
    **PLOTLY_LAYOUT, height=320,
    title=dict(text="Recommendation priority matrix — bubble = observations addressed · X=ease · Y=impact",
               font=dict(size=13)),
    xaxis=dict(title="Ease of implementation →  (1=easy, 3=hard)",
               tickvals=[1,2,3], ticktext=["Easy","Moderate","Hard"],
               gridcolor="rgba(0,0,0,0.07)"),
    yaxis=dict(title="↑ Impact on RM activities",
               tickvals=[1,2,3], ticktext=["Lower","Medium","High impact"],
               gridcolor="rgba(0,0,0,0.07)"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
)
st.plotly_chart(fig_matrix, use_container_width=True)

# Recommendation cards
if len(filtered_rec) == 0:
    st.info("No recommendations match the current sidebar filters.")
else:
    badge_class = {1:"rec-p1", 2:"rec-p2", 3:"rec-p3"}
    badge_label = {1:"P1 — Act Now", 2:"P2 — Near-term", 3:"P3 — Strategic"}

    for p in sorted(filtered_rec["Priority"].unique()):
        sub = filtered_rec[filtered_rec["Priority"] == p]
        ncols = min(3, len(sub))
        cols = st.columns(ncols)
        for i, (_, row) in enumerate(sub.iterrows()):
            with cols[i % ncols]:
                qw = '<span class="quick-win">Quick Win</span>' if row["Quick_win"] else ""
                st.markdown(f"""
                <div class="rec-card">
                  <span class="rec-badge {badge_class[p]}">{badge_label[p]}</span>{qw}
                  <div class="rec-title">{row['Title']}</div>
                  <div class="rec-body">{row['Body']}</div>
                </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SECTION 7 — DIGITIZATION ECONOMICS
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">07</span>
    <span class="section-title">Digitization Economics — Scenario Comparison</span>
    <span class="section-desc">Adjust sidebar cost model controls to see projections update live</span>
</div>""", unsafe_allow_html=True)

col_l, col_m = st.columns(2)

with col_l:
    econ_data = {
        "Scenario": ["Option A\n(Vendor Full)", "Option B\n(Intern)"],
        "Upfront_cost": [3_000_000, 0],
        "Annual_cost":  [0, 8_500],
        "Boxes":        [30_500, 12_222],
        "Break_even_yr":[24, 16],
        "Net_savings":  [None, 2_900],
    }
    econ_df = pd.DataFrame(econ_data)

    fig_econ = go.Figure()
    fig_econ.add_trace(go.Bar(
        name="Upfront cost ($)",
        x=econ_df["Scenario"], y=econ_df["Upfront_cost"],
        marker_color=COLORS["hardcopy"],
        hovertemplate="<b>%{x}</b><br>Upfront: $%{y:,.0f}<extra></extra>"
    ))
    fig_econ.add_trace(go.Bar(
        name="Annual ongoing cost ($)",
        x=econ_df["Scenario"], y=econ_df["Annual_cost"] * 16,
        marker_color=COLORS["amber"],
        hovertemplate="<b>%{x}</b><br>16-yr running total: $%{y:,.0f}<extra></extra>"
    ))
    fig_econ.update_layout(
        **PLOTLY_LAYOUT, barmode="group", height=300,
        title=dict(text="Total cost comparison (16-yr horizon)", font=dict(size=13)),
        xaxis=dict(gridcolor="rgba(0,0,0,0)"),
        yaxis=dict(title="Cost ($)", gridcolor="rgba(0,0,0,0.07)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_econ, use_container_width=True)

with col_m:
    # Break-even timeline scatter
    fig_be = go.Figure()
    fig_be.add_trace(go.Scatter(
        x=[16, 24], y=[2_900, 87_000 * 24],
        mode="markers+text",
        marker=dict(size=[20, 30], color=[COLORS["amber"], COLORS["green"]],
                    line=dict(width=2, color="white")),
        text=["Option B\n$2,900 net", "Option A\n$2.1M saved"],
        textposition=["top center", "top center"],
        textfont=dict(size=10, family="DM Mono, monospace"),
        hovertemplate="Break-even: year %{x}<br>Net benefit: $%{y:,.0f}<extra></extra>"
    ))
    fig_be.update_layout(
        **PLOTLY_LAYOUT, height=300,
        title=dict(text="Break-even year vs. net benefit", font=dict(size=13)),
        xaxis=dict(title="Years to break-even", gridcolor="rgba(0,0,0,0.07)", range=[10, 30]),
        yaxis=dict(title="Net financial benefit ($)", gridcolor="rgba(0,0,0,0.07)"),
    )
    st.plotly_chart(fig_be, use_container_width=True)

# ─────────────────────────────────────────────
#  CROSS-CHART INTERACTION EXPLAINER
# ─────────────────────────────────────────────
st.markdown("""<div class="section-head">
    <span class="section-num">📡</span>
    <span class="section-title">Cross-Chart Interaction Map — How the filters cascade</span>
    <span class="section-desc">Every sidebar control affects multiple downstream visualizations</span>
</div>""", unsafe_allow_html=True)

interaction_rows = [
    ("🎛️ Department group filter",
     "Format mix chart · VRC storage bar · Compliance heatmap · Bubble scatter · KPI strip · Table",
     "Selecting 'Public Safety' shows only Police, Fire, Sheriff, Emergency Comm across all charts"),
    ("📊 Minimum risk score",
     "All dept charts + KPI totals + Bubble scatter color gradient + Table sort",
     "Setting risk ≥ 8 isolates Critical depts — watch VRC cost KPI and compliance heatmap shrink"),
    ("📋 HC% threshold",
     "Format mix bar · VRC bar · FTE bar · Bubble scatter · Dept table",
     "Setting 50% shows only depts with majority hardcopy — primary digitization targets"),
    ("📈 Inflation rate slider",
     "10-yr cost projection line chart updates all three scenarios simultaneously",
     "Try 6% — gap between status quo and Option A widens significantly by 2034"),
    ("💵 Base VRC cost",
     "Cost projection chart · break-even analysis · annual cost KPI",
     "Increase to $120K to model post-contract renewal impact on all projection lines"),
    ("🗂️ Priority filter (recs)",
     "Recommendation bubble matrix · Recommendation cards section",
     "Show only P1 — see how the 5 highest-impact items cluster in the top-left of the matrix"),
    ("🏷️ Group filter (recs)",
     "Recommendation cards + bubble matrix",
     "Select 'Improve eRM' to isolate the digital records modernization track"),
]

for control, affects, example in interaction_rows:
    col1, col2, col3 = st.columns([1.2, 1.8, 2])
    with col1:
        st.markdown(f"<div style='background:#0f0e0c;color:#f5f2ec;padding:8px 12px;border-radius:6px;"
                    f"font-size:0.75rem;font-weight:600;margin-bottom:6px;'>{control}</div>",
                    unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div style='background:#eef5fb;border:1px solid #2a5f8f33;padding:8px 12px;"
                    f"border-radius:6px;font-size:0.7rem;color:#2a5f8f;margin-bottom:6px;"
                    f"font-family:DM Mono,monospace;'>⚡ Affects:<br>{affects}</div>",
                    unsafe_allow_html=True)
    with col3:
        st.markdown(f"<div style='background:#f5f2ec;border:1px solid rgba(0,0,0,0.08);padding:8px 12px;"
                    f"border-radius:6px;font-size:0.7rem;color:#6b6760;margin-bottom:6px;'>"
                    f"💡 Try: {example}</div>",
                    unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<div class="dash-footer">
  <span>Chesterfield County · Records Management Assessment · IT Cadre · December 13, 2024</span>
  <span>Dashboard built with Streamlit + Plotly · 30 departments · 86-page source report</span>
</div>
""", unsafe_allow_html=True)