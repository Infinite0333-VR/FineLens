# 🔍 FineLens

**Read the fine print before it reads you.**

FineLens helps first-time tenants in India understand rent agreements. Paste the agreement text and FineLens:

- finds the clauses that matter,
- rates each one **High / Medium / Low** risk,
- explains it in very simple language, and
- suggests what to ask the landlord.

Supported explanation languages: English, Hindi, Bengali, French, Portuguese, Tamil, Marathi, Telugu, Kannada.

## Who is it for?
Students and young professionals renting a flat or PG for the first time, who often sign agreements they cannot fully understand.

## Tech stack
- Python + Streamlit (web app, hosted on Streamlit Community Cloud)
- Google Gemini API (clause analysis, severity rating, multi-language explanations)
- Adaption (training-data generation and translation for the clause-risk dataset)

## How Adaption was used
EDIT THIS SECTION: write only what you really did in Adaption (for example: "We used Invent a Dataset to generate a rent-clause dataset with severity labels and Expand Your Dataset to translate it into 8 languages.").

## Run it locally
```
pip install -r requirements.txt
set GEMINI_API_KEY=your_key_here      (Windows)   |   export GEMINI_API_KEY=your_key_here   (Mac/Linux)
streamlit run app.py
```
On Streamlit Cloud, add `GEMINI_API_KEY = "your_key"` under the app's Settings > Secrets.

## Disclaimer
FineLens gives general information and is not legal advice.

## Team
Rackonomics: Rack It Up 2026 Hackathon
