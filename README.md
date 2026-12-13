# 🔍 FineLens

**Read the fine print before it reads you.**

FineLens is an early prototype that helps people understand documents full of fine print. **Today it supports rental agreements.** The plan is to extend it to loan agreements, insurance policies, employment contracts, terms and conditions, and any other document with fine print.

For rent agreements, paste the agreement text and FineLens:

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
We used Adaption's Invent a Dataset to generate a 1,000-example dataset of Indian rent-agreement clauses (category, High/Medium/Low risk level, plain-language explanation, and a question to ask the landlord). A cleaned, structured version is in `data/finelens_rent_clauses_clean.jsonl`. We then expanded it with Expand Your Dataset and started training a model with AutoScientist. The live app currently uses the Gemini API for analysis; plugging in the Adaption-trained model is our next step.

EDIT THIS SECTION to match exactly what you completed in Adaption, and delete this line.

## Roadmap
1. Rent agreements (built, prototype)
2. Loan and insurance documents
3. Employment contracts, terms and conditions, and any document with fine print
4. PDF and photo upload, voice explanations, lawyer-verified training data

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
