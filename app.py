import streamlit as st
import requests
from datetime import datetime
from utils.scorer import score_lead
from utils.data import get_sample_leads, INDUSTRY_OPTIONS, BUDGET_OPTIONS, TIMELINE_OPTIONS, SOURCE_OPTIONS

st.set_page_config(
    page_title="LeadPulse — AI Lead Scoring Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ─── SESSION STATE ───────────────────────────────────────────────
if "leads" not in st.session_state:
    st.session_state.leads = get_sample_leads()
if "selected_lead" not in st.session_state:
    st.session_state.selected_lead = None
if "make_webhook_url" not in st.session_state:
    st.session_state.make_webhook_url = ""


# ─── HELPERS ─────────────────────────────────────────────────────
def score_badge(score):
    if score >= 80:
        return "badge-hot", "🔥 HOT"
    elif score >= 60:
        return "badge-warm", "⚡ WARM"
    elif score >= 40:
        return "badge-cool", "🌀 COOL"
    else:
        return "badge-cold", "❄️ COLD"


def render_score_ring(score):
    color = (
        "#ff4b4b" if score >= 80 else
        "#ff9f43" if score >= 60 else
        "#54a0ff" if score >= 40 else
        "#a0a0b0"
    )
    return f"""
    <div class="score-ring-container">
        <svg width="110" height="110" viewBox="0 0 110 110">
            <circle cx="55" cy="55" r="46" fill="none" stroke="#1e1e2e" stroke-width="10"/>
            <circle cx="55" cy="55" r="46" fill="none" stroke="{color}" stroke-width="10"
                stroke-dasharray="{2.89 * score} {289 - 2.89 * score}"
                stroke-dashoffset="72.25"
                stroke-linecap="round"/>
        </svg>
        <div class="score-ring-text" style="color:{color}">{score}</div>
    </div>
    """


def trigger_make_webhook(lead: dict, webhook_url: str):
    """Send lead data to Make.com webhook. Returns (success, message)."""
    if not webhook_url.strip():
        return False, "⚠️ No webhook URL set. Paste your Make.com URL in the sidebar under ⚙️ Make.com Settings."
    if not webhook_url.strip().startswith("https://hook."):
        return False, "❌ Invalid URL. Make.com webhooks start with: https://hook.eu1.make.com/... or https://hook.make.com/..."

    score = lead.get("score", 0)
    tier = "HOT" if score >= 80 else "WARM" if score >= 60 else "COOL" if score >= 40 else "COLD"

    payload = {
        "lead_id":             lead.get("id"),
        "name":                lead.get("name"),
        "company":             lead.get("company"),
        "email":               lead.get("email"),
        "industry":            lead.get("industry"),
        "budget":              lead.get("budget"),
        "timeline":            lead.get("timeline"),
        "source":              lead.get("source"),
        "pain_points":         lead.get("pain_points"),
        "score":               score,
        "tier":                tier,
        "ai_summary":          lead.get("ai_summary"),
        "recommended_actions": lead.get("recommended_actions", []),
        "submitted_at":        lead.get("submitted_at"),
        "triggered_at":        datetime.now().isoformat(),
    }

    try:
        resp = requests.post(webhook_url.strip(), json=payload, timeout=10)
        if resp.status_code == 200:
            return True, f"✅ Sent to Make.com! Scenario triggered for **{lead['name']}** (Score: {score} · {tier})."
        else:
            return False, f"❌ Make.com returned HTTP {resp.status_code}. Response: {resp.text[:300]}"
    except requests.exceptions.Timeout:
        return False, "❌ Timed out. Check that your Make.com scenario is turned ON."
    except requests.exceptions.ConnectionError:
        return False, "❌ Connection failed. Double-check the webhook URL."
    except Exception as e:
        return False, f"❌ Unexpected error: {str(e)}"


# ─── SIDEBAR ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">⚡ LeadPulse</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-subtitle">AI Lead Scoring Engine</div>', unsafe_allow_html=True)
    st.markdown("---")

    # ── Submit New Lead ───────────────────────────────────────────
    st.markdown("### 📥 Submit New Lead")
    with st.form("lead_form", clear_on_submit=True):
        name        = st.text_input("Contact Name", placeholder="Jane Smith")
        company     = st.text_input("Company", placeholder="Acme Corp")
        email       = st.text_input("Email", placeholder="jane@acme.com")
        industry    = st.selectbox("Industry", INDUSTRY_OPTIONS)
        budget      = st.selectbox("Budget Range", BUDGET_OPTIONS)
        timeline    = st.selectbox("Timeline", TIMELINE_OPTIONS)
        source      = st.selectbox("Lead Source", SOURCE_OPTIONS)
        pain_points = st.text_area("Pain Points / Notes", placeholder="Describe their challenges...", height=90)
        submitted   = st.form_submit_button("⚡ Score This Lead", use_container_width=True)

    if submitted and name and company:
        with st.spinner("Analyzing lead with AI..."):
            new_lead = {
                "id":           len(st.session_state.leads) + 1,
                "name":         name,
                "company":      company,
                "email":        email,
                "industry":     industry,
                "budget":       budget,
                "timeline":     timeline,
                "source":       source,
                "pain_points":  pain_points,
                "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            scored = score_lead(new_lead)
            st.session_state.leads.insert(0, scored)
            st.session_state.selected_lead = scored
            st.success(f"Lead scored: **{scored['score']}/100**")
            st.rerun()

    st.markdown("---")

    # ── Filters ───────────────────────────────────────────────────
    st.markdown("### 🔧 Filters")
    filter_status = st.multiselect(
        "Filter by Status",
        ["🔥 HOT", "⚡ WARM", "🌀 COOL", "❄️ COLD"],
        default=["🔥 HOT", "⚡ WARM", "🌀 COOL", "❄️ COLD"]
    )
    sort_by = st.selectbox("Sort by", ["Score (High→Low)", "Score (Low→High)", "Newest First"])

    st.markdown("---")

    # ── Make.com Settings ─────────────────────────────────────────
    st.markdown("### ⚙️ Make.com Settings")
    st.caption("Paste your webhook URL below to enable the Trigger Make.com button on each lead.")

    webhook_input = st.text_input(
        "Webhook URL",
        value=st.session_state.make_webhook_url,
        placeholder="https://hook.eu1.make.com/abc123...",
        key="webhook_input_field"
    )
    st.session_state.make_webhook_url = webhook_input

    if webhook_input:
        st.success("🟢 Webhook URL saved — button is active")
    else:
        st.warning("🔴 No URL yet — paste one above")

    with st.expander("📖 How to get your Make.com URL"):
        st.markdown("""
**Step 1** — Go to [make.com](https://make.com) → create a new scenario

**Step 2** — Click **+** → search **Webhooks** → pick **Custom webhook**

**Step 3** — Click **Add** → name it → **Save** → copy the URL

**Step 4** — Paste that URL in the field above

**Step 5** — Add actions after the webhook:
- 💬 **Slack** → notify your sales team
- 📧 **Gmail** → email the lead
- 📊 **Google Sheets** → log to pipeline
- 🗂 **HubSpot** → create a CRM contact

**Step 6** — Turn the scenario **ON** in Make.com
        """)

    st.markdown("---")

    # ── Pipeline Stats ────────────────────────────────────────────
    all_leads = st.session_state.leads
    _total = len(all_leads)
    _hot   = sum(1 for l in all_leads if l.get("score", 0) >= 80)
    _warm  = sum(1 for l in all_leads if 60 <= l.get("score", 0) < 80)
    _avg   = round(sum(l.get("score", 0) for l in all_leads) / max(_total, 1))

    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-row"><span>Total Leads</span><span class="stat-val">{_total}</span></div>
        <div class="stat-row"><span>🔥 Hot Leads</span><span class="stat-val hot">{_hot}</span></div>
        <div class="stat-row"><span>⚡ Warm Leads</span><span class="stat-val warm">{_warm}</span></div>
        <div class="stat-row"><span>Avg Score</span><span class="stat-val">{_avg}</span></div>
    </div>
    """, unsafe_allow_html=True)


# ─── MAIN CONTENT ────────────────────────────────────────────────
st.markdown('<h1 class="main-title">Lead Scoring Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p class="main-subtitle">AI-powered qualification · Real-time scoring · Make.com integrated</p>', unsafe_allow_html=True)

leads = st.session_state.leads
total           = len(leads)
hot             = sum(1 for l in leads if l.get("score", 0) >= 80)
warm            = sum(1 for l in leads if 60 <= l.get("score", 0) < 80)
avg_score       = round(sum(l.get("score", 0) for l in leads) / max(total, 1))
conversion_rate = round((hot / max(total, 1)) * 100)

m1, m2, m3, m4, m5 = st.columns(5)
for col, label, val, icon in [
    (m1, "Total Leads", total,                ""),
    (m2, "Hot Leads",   hot,                  "🔥"),
    (m3, "Warm Leads",  warm,                 "⚡"),
    (m4, "Avg Score",   avg_score,            "📊"),
    (m5, "Hot Rate",    f"{conversion_rate}%","🎯"),
]:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div class="metric-val">{val}</div>
            <div class="metric-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Filter & Sort ─────────────────────────────────────────────────
status_map = {"🔥 HOT": (80, 101), "⚡ WARM": (60, 80), "🌀 COOL": (40, 60), "❄️ COLD": (0, 40)}
filtered_leads = [
    l for l in leads
    if any(status_map[s][0] <= l.get("score", 0) < status_map[s][1] for s in filter_status)
]
if sort_by == "Score (High→Low)":
    filtered_leads = sorted(filtered_leads, key=lambda x: x.get("score", 0), reverse=True)
elif sort_by == "Score (Low→High)":
    filtered_leads = sorted(filtered_leads, key=lambda x: x.get("score", 0))
else:
    filtered_leads = sorted(filtered_leads, key=lambda x: x.get("submitted_at", ""), reverse=True)

# ── Two-column layout ─────────────────────────────────────────────
col_list, col_detail = st.columns([2, 3], gap="large")

with col_list:
    st.markdown(f'<div class="panel-title">📋 Leads <span class="count-badge">{len(filtered_leads)}</span></div>', unsafe_allow_html=True)

    for lead in filtered_leads:
        score = lead.get("score", 0)
        badge_cls, badge_text = score_badge(score)
        is_selected = (
            st.session_state.selected_lead is not None and
            st.session_state.selected_lead["id"] == lead["id"]
        )
        card_cls    = "lead-card selected" if is_selected else "lead-card"
        score_color = (
            "#ff4b4b" if score >= 80 else
            "#ff9f43" if score >= 60 else
            "#54a0ff" if score >= 40 else
            "#a0a0b0"
        )

        st.markdown(f"""
        <div class="{card_cls}">
            <div class="lead-card-top">
                <div>
                    <div class="lead-name">{lead['name']}</div>
                    <div class="lead-company">{lead['company']} · {lead.get('industry','')}</div>
                </div>
                <div class="lead-right">
                    <div class="score-num" style="color:{score_color}">{score}</div>
                    <div class="{badge_cls}">{badge_text}</div>
                </div>
            </div>
            <div class="lead-card-meta">
                <span>💰 {lead.get('budget','')}</span>
                <span>⏱ {lead.get('timeline','')}</span>
                <span>📡 {lead.get('source','')}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("View Details", key=f"btn_{lead['id']}", use_container_width=True):
            st.session_state.selected_lead = lead
            st.rerun()

with col_detail:
    if st.session_state.selected_lead:
        lead      = st.session_state.selected_lead
        score     = lead.get("score", 0)
        badge_cls, badge_text = score_badge(score)

        st.markdown('<div class="panel-title">🔍 Lead Intelligence</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="detail-header">
            <div class="detail-info">
                <div class="detail-name">{lead['name']}</div>
                <div class="detail-company">{lead['company']}</div>
                <div class="detail-email">✉ {lead.get('email', 'N/A')}</div>
            </div>
            <div>
                {render_score_ring(score)}
                <div style="text-align:center;margin-top:6px">
                    <span class="{badge_cls}">{badge_text}</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        breakdown = lead.get("breakdown", {})
        if breakdown:
            st.markdown("#### Score Breakdown")
            for label, key in [
                ("💰 Budget Fit",       "budget_score"),
                ("⏱ Timeline Urgency", "timeline_score"),
                ("🎯 Intent Signals",   "intent_score"),
                ("🏢 Company Fit",      "company_score"),
                ("📡 Source Quality",   "source_score"),
            ]:
                pct = int(breakdown.get(key, 0))
                bar_color = (
                    "#ff4b4b" if pct >= 80 else
                    "#ff9f43" if pct >= 60 else
                    "#54a0ff" if pct >= 40 else
                    "#a0a0b0"
                )
                st.markdown(f"""
                <div class="breakdown-row">
                    <span class="breakdown-label">{label}</span>
                    <div class="breakdown-bar-bg">
                        <div class="breakdown-bar" style="width:{pct}%;background:{bar_color}"></div>
                    </div>
                    <span class="breakdown-score">{pct}</span>
                </div>
                """, unsafe_allow_html=True)

        summary = lead.get("ai_summary", "")
        if summary:
            st.markdown("#### 🤖 AI Qualification Summary")
            st.markdown(f'<div class="ai-summary">{summary}</div>', unsafe_allow_html=True)

        st.markdown("#### 📋 Lead Details")
        d1, d2 = st.columns(2)
        for col, fields in [
            (d1, [("Industry", lead.get("industry","N/A")), ("Budget", lead.get("budget","N/A")), ("Timeline", lead.get("timeline","N/A"))]),
            (d2, [("Source", lead.get("source","N/A")), ("Submitted", lead.get("submitted_at","N/A")), ("Status", badge_text)]),
        ]:
            with col:
                for k, v in fields:
                    st.markdown(f'<div class="detail-field"><span class="field-key">{k}</span><span class="field-val">{v}</span></div>', unsafe_allow_html=True)

        pain = lead.get("pain_points", "")
        if pain:
            st.markdown("#### 💬 Pain Points")
            st.markdown(f'<div class="pain-box">{pain}</div>', unsafe_allow_html=True)

        actions = lead.get("recommended_actions", [])
        if actions:
            st.markdown("#### ✅ Recommended Next Steps")
            for i, action in enumerate(actions, 1):
                st.markdown(f'<div class="action-item"><span class="action-num">{i}</span>{action}</div>', unsafe_allow_html=True)

        # ── Action Buttons ────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        btn1, btn2, btn3 = st.columns(3)

        with btn1:
            if st.button("📧 Send to CRM", use_container_width=True, key="crm_btn"):
                st.info("Connect your CRM API in utils/scorer.py to enable this.")

        with btn2:
            if st.button("📤 Trigger Make.com", use_container_width=True, key="make_btn"):
                with st.spinner("Sending to Make.com..."):
                    ok, msg = trigger_make_webhook(lead, st.session_state.make_webhook_url)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

        with btn3:
            if st.button("🗑 Disqualify", use_container_width=True, key="disq_btn"):
                st.session_state.leads = [
                    l for l in st.session_state.leads if l["id"] != lead["id"]
                ]
                st.session_state.selected_lead = None
                st.rerun()

    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">⚡</div>
            <div class="empty-title">Select a Lead</div>
            <div class="empty-sub">Click any lead from the list to view AI-powered scoring details, breakdown analysis, and recommended actions.</div>
        </div>
        """, unsafe_allow_html=True)