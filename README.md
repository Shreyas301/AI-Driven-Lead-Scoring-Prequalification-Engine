# ⚡ LeadPulse — AI Lead Scoring & Prequalification Engine

> An end-to-end AI-powered automation that instantly scores and pre-qualifies
> inbound leads based on budget, timeline, intent signals, and company fit.
> Built with Streamlit + Claude AI + Make.com integration.

---

## 📌 What Is LeadPulse?

LeadPulse is a **lead scoring and prequalification engine** designed for sales teams
and agencies who want to stop wasting time on bad leads.

When a new lead comes in, LeadPulse:

1. Scores them **0–100** using a weighted AI model
2. Tags them as 🔥 HOT / ⚡ WARM / 🌀 COOL / ❄️ COLD
3. Generates an **AI qualification summary** explaining the score
4. Recommends **next steps** tailored to the lead's tier
5. Optionally **fires a Make.com webhook** to trigger downstream automations
   (Slack alerts, CRM creation, email sequences, Google Sheets logging, etc.)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 AI Scoring | Claude AI scores every lead with a natural language summary |
| 📊 Score Breakdown | Visual bars for Budget, Timeline, Intent, Company Fit, Source |
| 🔥 Lead Tiers | HOT / WARM / COOL / COLD badges with color-coded scores |
| 📥 Lead Submission | Submit new leads via sidebar form and get scored instantly |
| 🔧 Filter & Sort | Filter by tier, sort by score or date |
| 📤 Make.com Webhook | One-click trigger to send lead data to any Make.com scenario |
| 🗑 Disqualify | Remove dead leads from the pipeline instantly |
| 📋 Lead Details | Full drill-down view with pain points, source, timeline, budget |
| 📈 Pipeline Stats | Live totals for hot leads, warm leads, average score, hot rate |

---

## 🧠 Scoring Model

LeadPulse scores each lead across **5 weighted dimensions**:

```
Budget Fit        ──────────────────────  30%
Timeline Urgency  ───────────────────     25%
Intent Signals    ──────────────          20%
Company Fit       ────────                15%
Source Quality    ──                      10%
```

### Score Tiers

```
80 – 100  →  🔥 HOT   →  Immediate outreach by senior AE
60 –  79  →  ⚡ WARM  →  Follow up within 48 hours
40 –  59  →  🌀 COOL  →  Add to nurture sequence
 0 –  39  →  ❄️ COLD  →  Long-term nurture or disqualify
```

---

## 🗂 Project Structure

```
lead_scoring_engine/
│
├── app.py                  ← Main Streamlit app (UI + logic)
│
├── utils/
│   ├── scorer.py           ← AI scoring engine (Claude API calls)
│   └── data.py             ← Sample leads & dropdown constants
│
├── assets/
│   └── style.css           ← Dark theme styles (Space Mono + DM Sans)
│
├── requirements.txt        ← Python dependencies
└── README.md               ← You are here
```

---

## ⚙️ Requirements

- Python 3.10 or higher
- An [Anthropic API key](https://console.anthropic.com/) (for AI scoring)
- A [Make.com account](https://make.com) (optional, for webhook automation)

---

## 🚀 How to Run

### Step 1 — Download the project

Save the `lead_scoring_engine` folder to your computer.

### Step 2 — Open a terminal

Navigate into the project folder:

```bash
cd path/to/lead_scoring_engine
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Set your Anthropic API key

**Mac / Linux:**
```bash
export ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**Windows (Command Prompt):**
```cmd
set ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

> Get your API key at: https://console.anthropic.com/

### Step 5 — Run the app

```bash
streamlit run app.py
```

The app opens automatically at:

```
http://localhost:8501
```

---

## 💾 How to Save to Your Local Device

### Option A — Download from Claude (easiest)

1. Click the **download button** on the file Claude shared
2. Your browser saves `lead_scoring_engine.zip`
3. Unzip it — you'll get the full folder
4. Follow the **How to Run** steps above

### Option B — Copy files manually

If you received the files individually, recreate this exact folder structure:

```
lead_scoring_engine/
├── app.py
├── requirements.txt
├── README.md
├── utils/
│   ├── __init__.py        ← create this as an empty file
│   ├── scorer.py
│   └── data.py
└── assets/
    └── style.css
```

> ⚠️ The `utils/__init__.py` file must exist (even if empty) for Python imports to work.

### Option C — Save API key permanently (so you don't retype it every session)

**Mac / Linux** — add to `~/.zshrc` or `~/.bashrc`:
```bash
echo 'export ANTHROPIC_API_KEY=sk-ant-your-key-here' >> ~/.zshrc
source ~/.zshrc
```

**Windows** — set it permanently via System Properties:
```
Control Panel → System → Advanced → Environment Variables
→ New → Name: ANTHROPIC_API_KEY  Value: sk-ant-your-key-here
```

---

## 📤 Make.com Integration

LeadPulse can fire a webhook to Make.com whenever you click **Trigger Make.com**
on any lead. This lets you automate:

- 💬 Slack alert to your sales channel
- 📧 Email notification to your AE
- 📊 Row added to a Google Sheets pipeline tracker
- 🗂 Contact created in HubSpot or Salesforce

### Setup

```
1. Go to make.com → Create a new scenario
2. Add module: Webhooks → Custom webhook
3. Click Add → name it → Save → copy the URL
4. Paste the URL into the app sidebar under ⚙️ Make.com Settings
5. Add your action modules after the webhook trigger
6. Turn the scenario ON in Make.com
```

### Payload sent to Make.com

```json
{
  "lead_id": 1,
  "name": "Jane Smith",
  "company": "Acme Corp",
  "email": "jane@acme.com",
  "industry": "SaaS / Software",
  "budget": "$50,000 – $100,000",
  "timeline": "1–3 months",
  "source": "Referral",
  "pain_points": "Our sales cycle is too long...",
  "score": 84,
  "tier": "HOT",
  "ai_summary": "Strong lead with clear budget authority...",
  "recommended_actions": [
    "Call within 24 hours",
    "Send relevant case study",
    "Loop in senior AE"
  ],
  "submitted_at": "2026-04-22 14:30",
  "triggered_at": "2026-04-22T14:35:00.000Z"
}
```

---

## 🛠 Troubleshooting

```
ERROR: ModuleNotFoundError: No module named 'streamlit'
FIX:   pip install -r requirements.txt

ERROR: AuthenticationError: invalid x-api-key
FIX:   Make sure ANTHROPIC_API_KEY is set correctly in your terminal

ERROR: FileNotFoundError: assets/style.css
FIX:   Run the app from inside the lead_scoring_engine/ folder
       cd lead_scoring_engine && streamlit run app.py

ERROR: Make.com button says "Invalid URL"
FIX:   Your webhook URL must start with https://hook.
       Copy it again directly from Make.com

ERROR: Make.com button says "Timed out"
FIX:   Your Make.com scenario is not turned ON — flip the toggle in Make.com
```

---

## 📦 Dependencies

```
streamlit>=1.32.0     ← Web UI framework
anthropic>=0.25.0     ← Claude AI API client
requests              ← HTTP calls to Make.com webhook
```

Install all at once:

```bash
pip install -r requirements.txt
```

---

*Built with Streamlit · Claude AI · Make.com*
