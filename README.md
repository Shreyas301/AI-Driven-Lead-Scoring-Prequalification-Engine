# ⚡ LeadPulse — AI Lead Scoring Engine

An AI-powered lead scoring and prequalification engine built with Streamlit and Claude AI. Score inbound leads in real-time based on budget, timeline, intent signals, and company fit.

## Features

- **AI-Powered Scoring** — Scores every lead 0–100 using Claude AI with weighted criteria
- **Score Breakdown** — Visual breakdown of Budget Fit, Timeline Urgency, Intent Signals, Company Fit, Source Quality
- **AI Qualification Summary** — Natural language explanation of why a lead scored the way it did
- **Recommended Next Steps** — AI-generated action items tailored to each lead's score tier
- **Lead Pipeline View** — Filter and sort leads by status (HOT / WARM / COOL / COLD)
- **Make.com Ready** — CTA buttons wired for Make.com webhook integration
- **Real-time Submission** — Submit new leads via sidebar form and get scored instantly

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your API key

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

### 3. Run the app

```bash
streamlit run app.py
```

## Project Structure

```
lead_scoring_engine/
├── app.py                  # Main Streamlit application
├── requirements.txt
├── assets/
│   └── style.css           # Dark theme UI styles
└── utils/
    ├── scorer.py           # AI scoring logic (Claude API)
    └── data.py             # Sample leads & dropdown constants
```

## Scoring Model

| Factor           | Weight | Description                         |
|-----------------|--------|-------------------------------------|
| Budget Fit       | 30%    | Budget range alignment              |
| Timeline Urgency | 25%    | How soon they want to move          |
| Intent Signals   | 20%    | Pain point specificity & depth      |
| Company Fit      | 15%    | Industry vertical match             |
| Source Quality   | 10%    | Lead source reliability             |

## Score Tiers

| Score | Tier | Action |
|-------|------|--------|
| 80–100 | 🔥 HOT | Immediate outreach by senior AE |
| 60–79  | ⚡ WARM | Follow up within 48hrs |
| 40–59  | 🌀 COOL | Nurture sequence |
| 0–39   | ❄️ COLD | Long-term nurture or disqualify |

## Make.com Integration

Connect the "Trigger Make.com" button to your webhook URL in `app.py` to automatically:
- Create CRM records
- Send Slack notifications for HOT leads
- Trigger email sequences based on score tier
- Update Google Sheets pipeline trackers
