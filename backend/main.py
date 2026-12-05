import io, json
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
import llm
from data import JOBS as SAMPLE
from search import Index

f = Path(__file__).with_name("jobs.json")  # created by ingest_adzuna.py, otherwise sample data is used
JOBS = json.loads(f.read_text()) if f.exists() else SAMPLE
BY_ID = {j["id"]: j for j in JOBS}
index = Index(JOBS)
app = FastAPI(title="JobLens")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def search(q="", location="", type_="", min_salary=0, profile=None, k=20):
    idx = [i for i, j in enumerate(JOBS) if (not location or j["location"] == location) and (not type_ or j["type"] == type_) and j["salary_max"] >= min_salary]
    if not q and not profile:
        return [dict(JOBS[i], score=None, matched=[], missing=[]) for i in idx]
    query = " ".join(filter(None, [q, " ".join(profile["skills"] + profile["preferred_roles"]) + " " + profile["summary"] if profile else ""]))
    out = []
    for i, _, rel in index.rank(query, idx):
        j = dict(JOBS[i], score=None, matched=[], missing=[])
        if profile:
            have = set(profile["skills"]); m = [s for s in j["skills"] if s in have]
            yrs = profile["years_experience"]; fit = 1 if yrs >= j["exp"] else max(0, 1 - (j["exp"] - yrs) / 3)
            j.update(matched=m, missing=[s for s in j["skills"] if s not in have],
                     score=round(100 * (0.5 * rel + 0.35 * len(m) / max(1, len(j["skills"])) + 0.15 * fit)))
        out.append(j)
    if profile: out.sort(key=lambda j: -j["score"])
    return out if profile else out[:k]

@app.get("/api/meta")
def meta():
    return {"locations": sorted({j["location"] for j in JOBS}), "types": sorted({j["type"] for j in JOBS}), "retrieval": index.mode, "llm": llm.enabled()}

@app.get("/api/jobs")
def jobs(q: str = "", location: str = "", type: str = "", min_salary: int = 0):
    return {"jobs": search(q, location, type, min_salary), "profile": None}

@app.post("/api/recommend")
async def recommend(file: UploadFile = File(...), q: str = Form(""), location: str = Form(""), type: str = Form(""), min_salary: int = Form(0)):
    data = await file.read()
    try:
        text = " ".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages) if file.filename.lower().endswith(".pdf") else data.decode("utf-8", errors="ignore")
    except Exception:
        raise HTTPException(400, "Could not read that file. Upload a text based PDF or a .txt resume.")
    if len(text.strip()) < 30:
        raise HTTPException(400, "No text found in the resume. Scanned PDFs need OCR first.")
    profile = llm.parse_resume(text)
    return {"jobs": search(q, location, type, min_salary, profile), "profile": profile}

class ExplainIn(BaseModel):
    profile: dict
    job_id: int

@app.post("/api/explain")
def explain(b: ExplainIn):
    if b.job_id not in BY_ID: raise HTTPException(404, "Unknown job")
    return {"text": llm.explain(b.profile, BY_ID[b.job_id])}

class ChatIn(BaseModel):
    question: str
    history: list = []
    profile: dict | None = None

@app.post("/api/chat")
def chat(b: ChatIn):
    top = search(b.question, profile=b.profile, k=6)[:6]
    return {"answer": llm.chat(b.question, top, b.history, b.profile), "jobs": top[:4]}
