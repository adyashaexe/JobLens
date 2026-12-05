import json, os, re, urllib.request
from skills import find_skills

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")  # change in .env if Google renames or retires it

def enabled():
    return bool(os.getenv("GEMINI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))

def _gemini(system, messages, max_tokens):
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]} for m in messages],
            "generationConfig": {"maxOutputTokens": max_tokens}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        parts = json.load(r)["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)

def _claude(system, messages, max_tokens):
    import anthropic
    r = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"]).messages.create(model=MODEL, max_tokens=max_tokens, system=system, messages=messages)
    return "".join(b.text for b in r.content if b.type == "text")

def _ask(system, messages, max_tokens=700):
    """One place for all LLM calls. Gemini is used if GEMINI_API_KEY is set, else Claude. Returns None on any failure."""
    try:
        if os.getenv("GEMINI_API_KEY"): return _gemini(system, messages, max_tokens)
        if os.getenv("ANTHROPIC_API_KEY"): return _claude(system, messages, max_tokens)
    except Exception as e:
        print(f"[JobLens] LLM call failed, using fallback: {e}")
    return None

def parse_resume(text):
    skills = set(find_skills(text))
    m = re.search(r"(\d+)\+?\s*(?:years|yrs)", text.lower())
    p = {"skills": [], "years_experience": int(m.group(1)) if m else 0, "education": "", "preferred_roles": [], "summary": ""}
    raw = _ask("Extract resume facts. Reply with JSON only: {\"skills\":[],\"years_experience\":0,\"education\":\"\",\"preferred_roles\":[],\"summary\":\"one sentence\"}",
               [{"role": "user", "content": text[:6000]}], 500)
    if raw:
        try:
            d = json.loads(re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip())
            p.update({k: d[k] for k in p if k in d})
            skills |= set(find_skills(" ".join(map(str, d.get("skills", [])))))
        except Exception:
            pass
    p["skills"] = sorted(skills)
    p["summary"] = p["summary"] or f'{len(skills)} skills detected'
    return p

def _ctx(jobs):
    return "\n".join(f'[{j["id"]}] {j["title"]} | {j["company"]} | {j["location"]} | {j["type"]} | {j["salary_min"]}-{j["salary_max"]} LPA | {j["exp"]}+ yrs | skills: {", ".join(j["skills"])} | {j["desc"]}' for j in jobs)

SYSTEM = "You are JobLens, a career assistant. Answer ONLY from the jobs listed below and never invent listings, companies or salaries. Be concise and concrete. Avoid em dashes.\n\nJOBS:\n"

def explain(profile, job):
    q = f'Candidate skills: {", ".join(profile["skills"])}; experience: {profile["years_experience"]} years; summary: {profile["summary"]}. In 3 short sentences explain why this job fits, the main gaps, and what to learn first.'
    out = _ask(SYSTEM + _ctx([job]), [{"role": "user", "content": q}], 300)
    if out: return out
    have = [s for s in job["skills"] if s in profile["skills"]]; miss = [s for s in job["skills"] if s not in profile["skills"]]
    return (f'You already cover {", ".join(have) or "none of the listed skills"}. ' +
            (f'To close the gap, learn {", ".join(miss)}, starting with {miss[0]}.' if miss else 'You match every listed skill.') +
            ' Add GEMINI_API_KEY for a fuller AI explanation.')

def chat(question, jobs, history, profile=None):
    msgs = [m for m in history[-6:] if m.get("role") in ("user", "assistant") and m.get("content")]
    while msgs and msgs[0]["role"] != "user": msgs.pop(0)
    prof = f'\nCandidate skills: {", ".join(profile["skills"])}; {profile["years_experience"]} years.' if profile else ""
    out = _ask(SYSTEM + _ctx(jobs) + prof, msgs + [{"role": "user", "content": question}])
    if out: return out
    top = "; ".join(f'{j["title"]} at {j["company"]} ({j["location"]}, {j["type"]}, {j["salary_min"]} to {j["salary_max"]} LPA)' for j in jobs[:3])
    return f"Closest matches: {top}. Add GEMINI_API_KEY to the backend .env to get full conversational answers."
