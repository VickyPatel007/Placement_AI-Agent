# TOPS Technologies — Agentic AI Job Application Ecosystem

A production-grade, multi-step Agentic AI system built with **Streamlit** that automates resume parsing, job discovery, cover letter generation, and email outreach.

---

## Features

- **Intelligent Resume Parsing** — Extracts role, skills, and experience level using Google Gemini 1.5 Flash via structured JSON prompts
- **Simulated Job Discovery** — Generates 3 mock job opportunities tailored to the candidate's role and location
- **AI Cover Letter Generator** — Creates unique, personalized cover letters per company using Gemini 1.5 Pro
- **Automated Email Dispatch** — Sends emails with the resume PDF attached via Gmail SMTP (with 20-second rate limiting)
- **Interview Prep Engine** — Produces 10 tailored interview questions at the end of the workflow
- **Glassmorphic UI** — Ocean wave animated gradient, Bootstrap Icons, dark terminal logger, and navy/sky blue TOPS branding

---

## Project Structure

```
TOPS_Agentic_Job_Eco/
├── app.py            # Streamlit entry point, UI layout, session state, orchestration
├── agents.py         # Gemini LLM logic, prompt engineering, JSON parsing
├── utils.py          # PDF extraction (pypdf) and SMTP email dispatch
├── style.css         # Ocean wave animation, glassmorphism, Bootstrap Icons
├── requirements.txt  # Pinned dependencies
└── .gitignore
```

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Configure in the sidebar
- Paste your **Gemini API Key** (get one at [aistudio.google.com](https://aistudio.google.com))
- Your Gmail and App Password are pre-filled (update as needed)
- Optionally override the job role and preferred location

### 4. Upload your resume (PDF) and click **Run Agent Workflow**

---

## Security

- API keys are never hardcoded — they are read from `st.secrets` (if a `.streamlit/secrets.toml` exists) or entered securely via a password input
- SMTP credentials use **Google App Passwords** (not your main Gmail password)
- The `.streamlit/secrets.toml` file is excluded from version control via `.gitignore`

---

## Tech Stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| Frontend     | Streamlit + Custom CSS              |
| Icons        | Bootstrap Icons (CDN)               |
| LLM          | Google Gemini 1.5 Flash / Pro       |
| PDF Parsing  | pypdf                               |
| Email        | smtplib (Gmail SMTP)                |
| State        | Streamlit Session State             |
| Data         | pandas                              |

---

## License
MIT — Built for TOPS Technologies AI Placement Program
