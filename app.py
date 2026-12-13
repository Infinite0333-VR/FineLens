import html
import json
import os

import requests
import streamlit as st

st.set_page_config(page_title="FineLens", page_icon="🔍", layout="wide")

LANGUAGES = [
    "English", "Hindi", "Bengali", "French", "Portuguese",
    "Tamil", "Marathi", "Telugu", "Kannada",
]

# Tried in order. If one is retired or rate limited, the next one is used.
MODELS = [
    "gemini-flash-latest",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
]

CATEGORIES = (
    "Rent and Rent Increase, Security Deposit, Lock-in Period, Notice and Termination, "
    "Maintenance and Repairs, Landlord Entry, Penalties and Fines, Utilities and Extra Charges, "
    "Guests and Sub-letting, Eviction, Registration and Legal Costs, Other"
)

SAMPLE = """RENT AGREEMENT
1. The monthly rent is Rs. 15,000, payable on or before the 5th of every month. For any delay, the Tenant shall pay a late fee of Rs. 500 per day.
2. The Tenant has paid a security deposit equal to six months' rent (Rs. 90,000). It is interest free and will be returned within 90 days after the Tenant vacates, after deductions decided solely by the Landlord.
3. This agreement has a lock-in period of 11 months. If the Tenant leaves earlier for any reason, the entire security deposit will be forfeited.
4. The Landlord may revise the rent at any time by giving 15 days notice. On renewal, the rent will increase by 15 percent.
5. The Tenant must give 3 months written notice to vacate. The Landlord may ask the Tenant to vacate by giving 7 days notice without assigning any reason.
6. The Landlord or his representatives may enter the premises at any time without prior notice for inspection.
7. All repairs, including structural repairs and plumbing leakages, shall be done by the Tenant at his own cost.
8. Electricity will be charged at Rs. 12 per unit and water and maintenance charges of Rs. 2,500 per month are payable in addition to the rent.
9. Overnight guests are not allowed without written permission of the Landlord. Sub-letting is strictly prohibited.
10. At the time of vacating, the Tenant shall pay Rs. 8,000 as painting charges irrespective of the condition of the flat.
11. In case of any dispute, the Tenant shall bear all legal costs of the Landlord."""

DEMO_RESULT = {
    "overall_risk": "High",
    "overall_summary": "This agreement is heavily tilted towards the landlord. The deposit, lock-in, notice and entry rules could cost you a lot of money. Try to negotiate the high-risk clauses before signing.",
    "clauses": [
        {"clause_text": "The Tenant has paid a security deposit equal to six months' rent (Rs. 90,000). It is interest free and will be returned within 90 days after the Tenant vacates, after deductions decided solely by the Landlord.",
         "category": "Security Deposit", "severity": "High", "severity_label": "High",
         "explanation": "You pay a very large deposit, and the landlord alone decides what to cut from it. Getting it back could take 3 months.",
         "ask_landlord": "Can the deposit be reduced to 2 months of rent, with deductions only for proven damage and a refund within 15 days?"},
        {"clause_text": "This agreement has a lock-in period of 11 months. If the Tenant leaves earlier for any reason, the entire security deposit will be forfeited.",
         "category": "Lock-in Period", "severity": "High", "severity_label": "High",
         "explanation": "If you leave early, even for a genuine reason, you lose your whole deposit.",
         "ask_landlord": "Can the penalty be limited to one month of rent instead of the full deposit?"},
        {"clause_text": "The Landlord or his representatives may enter the premises at any time without prior notice for inspection.",
         "category": "Landlord Entry", "severity": "Medium", "severity_label": "Medium",
         "explanation": "The landlord can walk in at any time, which takes away your privacy.",
         "ask_landlord": "Can entry be allowed only with 24 hours prior notice, except in emergencies?"},
        {"clause_text": "In case of any dispute, the Tenant shall bear all legal costs of the Landlord.",
         "category": "Registration and Legal Costs", "severity": "Medium", "severity_label": "Medium",
         "explanation": "Even if the landlord is at fault, you may have to pay his lawyer fees.",
         "ask_landlord": "Can each side bear their own legal costs?"},
    ],
}

COLORS = {
    "High": ("#b00020", "#fdecea", "🔴"),
    "Medium": ("#b26a00", "#fff4e0", "🟡"),
    "Low": ("#1b7a3e", "#e8f5e9", "🟢"),
}

PROMPT = """You are FineLens, an assistant that helps first-time tenants in India understand rent agreements.
Read the agreement text below and find the clauses that matter to a tenant. Skip boilerplate such as party names, addresses and signatures.

For every clause return an object with these keys:
- "clause_text": the exact original wording copied from the text (do not rewrite it)
- "category": the category written in {lang}, chosen from this list: {cats}
- "severity": exactly one of "High", "Medium", "Low" (always in English). High = could cause serious financial loss or loss of the home, or is clearly one-sided or possibly unfair. Medium = worth negotiating or clarifying. Low = standard and fair.
- "severity_label": the word for that risk level, written in {lang}
- "explanation": one or two short sentences in very simple {lang} (easy enough for a school student) saying what the clause means and why it matters to the tenant
- "ask_landlord": one polite question or change the tenant can request, written in {lang}

Also return:
- "overall_risk": "High", "Medium" or "Low" (English)
- "overall_summary": two or three simple sentences in {lang}

Rules:
- Return ONLY valid JSON in this shape: {"overall_risk": "...", "overall_summary": "...", "clauses": [ ... ]}
- Keep clauses in the order they appear. Maximum 15 clauses.
- Never invent clauses that are not in the text.
- If the text is not a rental agreement, return {"error": "not_an_agreement"}.
- Keep the Indian rental context in mind (security deposit size, notice periods, rent hikes, landlord entry, hidden charges). Do not quote specific laws or section numbers.

AGREEMENT TEXT:
\"\"\"
{text}
\"\"\"
"""


def get_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.environ.get("GEMINI_API_KEY", "")


def parse_json(raw):
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def call_gemini(prompt, key):
    last_err = "no model tried"
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        try:
            r = requests.post(
                url,
                headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                json=body,
                timeout=90,
            )
            if r.status_code == 200:
                parts = r.json()["candidates"][0]["content"]["parts"]
                raw = "".join(p.get("text", "") for p in parts)
                return parse_json(raw)
            last_err = f"{model}: HTTP {r.status_code} {r.text[:200]}"
        except Exception as e:  # network error, bad JSON, etc.
            last_err = f"{model}: {e}"
    raise RuntimeError(last_err)


@st.cache_data(show_spinner=False, ttl=3600)
def analyze(text, language, key):
    prompt = PROMPT.replace("{lang}", language).replace("{cats}", CATEGORIES).replace("{text}", text)
    return call_gemini(prompt, key)


def esc(x):
    return html.escape(str(x))


def render(result, show):
    clauses = result.get("clauses", [])
    counts = {"High": 0, "Medium": 0, "Low": 0}
    for c in clauses:
        counts[c.get("severity", "Low")] = counts.get(c.get("severity", "Low"), 0) + 1

    overall = result.get("overall_risk", "Medium")
    fg, bg, icon = COLORS.get(overall, COLORS["Medium"])
    st.markdown(
        f"<div style='padding:14px;border-radius:10px;background:{bg};color:{fg};font-size:18px'>"
        f"<b>{icon} Overall risk: {esc(overall)}</b><br>"
        f"<span style='color:#222;font-size:16px'>{esc(result.get('overall_summary', ''))}</span></div>",
        unsafe_allow_html=True,
    )
    st.write("")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Clauses found", len(clauses))
    m2.metric("🔴 High", counts["High"])
    m3.metric("🟡 Medium", counts["Medium"])
    m4.metric("🟢 Low", counts["Low"])
    st.write("")

    for c in clauses:
        sev = c.get("severity", "Low")
        if show != "All" and sev != show:
            continue
        fg, bg, icon = COLORS.get(sev, COLORS["Low"])
        label = c.get("severity_label", sev)
        st.markdown(
            f"<div style='border-left:6px solid {fg};background:{bg};padding:12px 14px;border-radius:8px;margin-bottom:12px'>"
            f"<div><b style='color:{fg}'>{icon} {esc(label)}</b> &nbsp;|&nbsp; <b>{esc(c.get('category', ''))}</b></div>"
            f"<div style='color:#555;font-style:italic;margin:6px 0'>“{esc(c.get('clause_text', ''))}”</div>"
            f"<div style='color:#111'>💡 {esc(c.get('explanation', ''))}</div>"
            f"<div style='color:#111;margin-top:6px'>🗣️ <b>Ask:</b> {esc(c.get('ask_landlord', ''))}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


# ---------------- UI ----------------
st.title("🔍 FineLens")
st.caption("Read the fine print before it reads you. Paste a rent agreement and see risky clauses in simple language.")
st.info(
    "🚧 **Early prototype.** FineLens currently analyzes **rental agreements**. "
    "Our vision is to cover every document with fine print."
)
st.markdown(
    "✅ **Rent agreements (live now)** &nbsp;|&nbsp; 🔜 Loan agreements &nbsp;|&nbsp; 🔜 Insurance policies "
    "&nbsp;|&nbsp; 🔜 Employment contracts &nbsp;|&nbsp; 🔜 Terms &amp; Conditions"
)

if "text" not in st.session_state:
    st.session_state.text = ""

top1, top2, top3 = st.columns([2, 2, 2])
with top1:
    language = st.selectbox("Explain in", LANGUAGES)
with top2:
    show = st.selectbox("Show clauses", ["All", "High", "Medium", "Low"])
with top3:
    st.write("")
    st.write("")
    if st.button("Load sample agreement"):
        st.session_state.text = SAMPLE

text = st.text_area("Paste your rent agreement text here", key="text", height=280)

if st.button("🔍 Analyze with FineLens", type="primary"):
    cleaned = text.strip()
    if len(cleaned) < 100:
        st.warning("Please paste a longer piece of the agreement (at least a few clauses).")
    elif len(cleaned) > 15000:
        st.warning("That is too long for one go. Please paste up to about 15,000 characters.")
    else:
        key = get_key()
        result, note = None, None
        if key:
            try:
                with st.spinner("FineLens is reading your agreement..."):
                    result = analyze(cleaned, language, key)
            except Exception:
                note = "The AI service is busy right now."
        else:
            note = "No API key is set for this app."
        if result is None and cleaned == SAMPLE.strip() and language == "English":
            result = DEMO_RESULT
            st.info(f"{note} Showing a saved demo result for the sample agreement.")
        if result is None:
            st.error(f"{note or 'Something went wrong.'} Please try again in a minute.")
        elif result.get("error") == "not_an_agreement":
            st.warning("This does not look like a rent agreement. Please paste the agreement text.")
        else:
            render(result, show)

st.divider()
st.caption(
    "⚠️ FineLens gives general information to help you understand an agreement. It is not legal advice. "
    "For important decisions, talk to a lawyer or a trusted adult."
)
