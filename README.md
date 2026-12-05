# 🔍 JobLens

### Search jobs by meaning. Match them to your resume.

A retrieval-augmented job finder with hybrid search, resume parsing, skill-gap scoring and answers grounded only in the listings it retrieved.

[![Python](https://img.shields.io/badge/Python-3.10+-4F46E5?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-backend-4F46E5?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-frontend-4F46E5?logo=react&logoColor=white)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-build-4F46E5?logo=vite&logoColor=white)](https://vitejs.dev/)

[![JobLens search in dark mode](docs/search-dark.png)](docs/search-dark.png)

> Screenshots were taken with the offline fallback models and no LLM, so the explanation and chat answers are the template versions.

> Everything works offline with no API key. Embeddings, Gemini and Adzuna are optional upgrades, and the app falls back gracefully when they are missing.

---

## Contents

[Features](#-features) · [Architecture](#-architecture) · [Quick start](#-quick-start) · [LLM setup](#-llm-setup) · [Real jobs](#-real-jobs) · [Configuration](#️-configuration) · [API](#-api) · [Scoring](#-scoring) · [Project structure](#-project-structure) · [Screenshots](#-screenshots) · [Development](#-development) · [Limitations](#-limitations)

## ✨ Features

|                          |                                                                                                   |
| ------------------------ | ------------------------------------------------------------------------------------------------- |
| **Hybrid search**        | Keyword search (TF-IDF) and semantic search (embeddings), merged with reciprocal rank fusion      |
| **Filters**              | Location, job type and minimum salary, combined with any search or resume match                   |
| **Resume matching**      | Upload a PDF or TXT. Skills, years of experience and a summary are extracted, then every job is scored |
| **Skill gaps**           | Each job lists the skills you already have and the skills to learn                                |
| **Skill normalisation**  | "ReactJS", "React.js" and "react" all count as one skill                                          |
| **Grounded AI answers**  | "Why this fits" and a chat assistant that answer only from retrieved jobs                         |
| **Flexible LLMs**        | Gemini (free tier), Claude, or no model at all                                                    |
| **Saved jobs**           | Bookmark jobs and filter to them. Saves persist in the browser                                    |
| **Interface**            | Indigo theme with light and dark toggle, cursor lens hero, slide-in job panel, responsive layout  |

## 🧠 Architecture

```mermaid
flowchart TB
    subgraph Indexing
        A["Jobs: sample data or Adzuna"] --> B["Skill tagging"]
        A --> C["TF-IDF index"]
        A --> D["Embeddings"]
    end
    subgraph Matching
        Q["Search text"] --> K["Keyword search"]
        R["Resume"] --> P["Profile parser"] --> V["Semantic search"]
        Q --> V
        K --> F["Reciprocal rank fusion"]
        V --> F
        F --> S["Scoring: semantic, skills, experience"]
        S --> J["Ranked jobs"]
        J --> L["LLM: explain and chat"]
    end
    C --> K
    D --> V
```

| Stage          | Details                                                                                                                     |
| -------------- | --------------------------------------------------------------------------------------------------------------------------- |
| **Indexing**   | Each job becomes one document: title, skills and description                                                                |
| **Retrieval**  | Keyword and semantic rankings are computed over the jobs that pass the filters                                              |
| **Fusion**     | `score = Σ 1 / (60 + rank)`, so raw scores never need calibrating                                                           |
| **Fallback**   | Without `sentence-transformers`, semantic search uses TF-IDF with latent semantic analysis, and `/api/meta` reports the mode |
| **Grounding**  | The LLM prompt contains only the retrieved jobs and tells the model not to invent listings                                  |
| **Resilience** | If an LLM call fails, the app prints the reason and returns a template answer instead                                       |

**Default embedding model:** `BAAI/bge-small-en-v1.5`

## 🚀 Quick start

You need **Python 3.10+** and **Node 18+**. Run the backend and the frontend in two terminals.

**Backend, macOS / Linux**

```bash
cd joblens/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

**Backend, Windows (PowerShell)**

```powershell
cd joblens\backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload --port 8000
```

**Frontend**

```bash
cd joblens/frontend
npm install
npm run dev
```

Open **[http://localhost:5173](http://localhost:5173)**.

The first start downloads the embedding model from Hugging Face, which can take a few minutes. For a lighter install, remove the `sentence-transformers` line from `requirements.txt`. Search then falls back to TF-IDF, and `http://localhost:8000/api/meta` shows `"retrieval": "tfidf-lsa"`.

## 🔑 LLM setup

With no key, explanations and chat answers are templates built from the retrieved jobs. Set the key in `backend/.env`, then **restart the server**.

| Provider             | Required            | Optional       |
| -------------------- | ------------------- | -------------- |
| Google Gemini (free) | `GEMINI_API_KEY`    | `GEMINI_MODEL` |
| Anthropic Claude     | `ANTHROPIC_API_KEY` | `CLAUDE_MODEL` |

If both keys are set, Gemini is used.

### Free option: Google Gemini

Create a key in [Google AI Studio](https://aistudio.google.com/apikey), then add it to `backend/.env`:

```
GEMINI_API_KEY=your-gemini-key
GEMINI_MODEL=gemini-3.8-flash
```

Pick a model that has a free tier in AI Studio and set its name in `GEMINI_MODEL`. Check `http://localhost:8000/api/meta` for `"llm": true`.

> ⚠️ The free tier is rate-limited, and Google may use what you send to improve its products. Resumes contain personal details, so do not upload real ones on the free tier, and never commit your key.

## 🌐 Real jobs

The app ships with 64 fictional sample jobs. To search real listings, get free keys at [developer.adzuna.com](https://developer.adzuna.com/), add `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` to `backend/.env`, then run this in `backend/`:

```bash
python ingest_adzuna.py "python developer" "data analyst" "react developer"
```

This writes `backend/jobs.json`. Restart the server and it replaces the sample data.

## ⚙️ Configuration

| Variable          | Default                  | Purpose                                              |
| ----------------- | ------------------------ | ---------------------------------------------------- |
| `GEMINI_API_KEY`  | empty                    | Enables Gemini for resume summaries, explanations, chat |
| `GEMINI_MODEL`    | `gemini-3.8-flash`       | Gemini model name                                    |
| `ANTHROPIC_API_KEY` | empty                  | Enables Claude, used only if no Gemini key is set    |
| `CLAUDE_MODEL`    | `claude-sonnet-5-5`      | Claude model name                                    |
| `EMBED_MODEL`     | `BAAI/bge-small-en-v1.5` | Sentence-transformers model for semantic search      |
| `USE_EMBEDDINGS`  | `1`                      | Set to `0` to force the TF-IDF fallback              |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | empty    | Needed only by `ingest_adzuna.py`                    |
| `ADZUNA_COUNTRY`  | `in`                     | Country code for Adzuna searches                     |

## 🔌 API

Interactive docs are at **[http://localhost:8000/docs](http://localhost:8000/docs)**.

| Method | Endpoint         | Does                                                          |
| ------ | ---------------- | ------------------------------------------------------------- |
| `GET`  | `/api/meta`      | Filter options, retrieval mode and whether an LLM is active   |
| `GET`  | `/api/jobs`      | Search and filter jobs                                        |
| `POST` | `/api/recommend` | Upload a resume (multipart) and get ranked jobs plus a profile |
| `POST` | `/api/explain`   | Explain why one job fits a profile                            |
| `POST` | `/api/chat`      | Ask a question answered from retrieved jobs                   |

```bash
curl "http://localhost:8000/api/jobs?q=python%20backend%20internship&type=Internship"

curl -X POST http://localhost:8000/api/recommend \
  -F "file=@resume.pdf" -F "location=Remote" -F "min_salary=8"
```

`/api/jobs` accepts `q`, `location`, `type` and `min_salary` (in LPA). `/api/recommend` accepts the same fields as form data. Responses hold `jobs` and `profile`, and each job includes `score`, `matched` and `missing` when a resume is used.

## 📊 Scoring

```
score = 50% semantic relevance + 35% skill overlap + 15% experience fit
```

| Part                   | How it is computed                                                                      |
| ---------------------- | --------------------------------------------------------------------------------------- |
| **Semantic relevance** | Similarity between the resume profile and the job, rescaled to 0 to 1 across candidates |
| **Skill overlap**      | Share of the job's skills found in the resume                                           |
| **Experience fit**     | 1 if your years meet the requirement, then drops to 0 over three missing years          |

Colour bands in the interface: 80% and above is green, 60 to 79% is amber, and below 60% is grey.

## 📁 Project structure

```
joblens/
├── docs/                   # Screenshots
├── backend/
│   ├── main.py             # FastAPI routes, filtering, scoring
│   ├── search.py           # Hybrid retrieval and rank fusion
│   ├── llm.py              # Resume parsing, explanations, chat, fallbacks
│   ├── skills.py           # Skill taxonomy and normalisation
│   ├── data.py             # 64 sample jobs
│   ├── ingest_adzuna.py    # Fetches real jobs into jobs.json
│   ├── test_api.py         # Backend tests
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── index.html
    └── src/
        ├── App.jsx         # Search, filters, resume upload, job panel
        ├── Chat.jsx        # Chat assistant
        └── index.css       # Light and dark themes
```

## 🛠 Development

```bash
# backend tests (from backend/, inside the virtual environment)
pip install pytest httpx
pytest

# production build of the dashboard (from frontend/)
npm run build
```

The frontend proxies `/api` to `http://localhost:8000`, so start the backend first.

## 🖼 Screenshots

**Resume matching.** Skills found in the resume, and every job ranked with a match ring.

[![Resume matching with score rings](docs/resume-match.png)](docs/resume-match.png)

**Job panel.** Skills you have, skills to learn, and a "Why this fits" explanation.

[![Job panel with skill gaps](docs/job-panel.png)](docs/job-panel.png)

**Chat.** Questions answered from the retrieved jobs.

[![Chat assistant](docs/chat.png)](docs/chat.png)

**Light mode.** The same layout with a filter applied.

[![JobLens in light mode](docs/search-light.png)](docs/search-light.png)

## 🚧 Limitations

- No OCR, so scanned PDFs are rejected
- Only skills in the built-in taxonomy are detected. Unlisted skills are ignored
- Years of experience come from phrases like "3 years" in the resume or from the LLM, so they can be wrong
- Scores are a heuristic and have not been validated against real hiring outcomes
- The sample jobs are fictional and exist only for demonstration
- Single user with no login: do not expose it to the internet as it is