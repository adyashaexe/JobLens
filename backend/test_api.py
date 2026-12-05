import os
os.environ["USE_EMBEDDINGS"] = "0"; os.environ.pop("ANTHROPIC_API_KEY", None)
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)
RESUME = b"Student with Python, Spring Boot, Java, SQL, Docker, React and machine learning projects. FPGA work."

def test_search_and_filters():
    r = c.get("/api/jobs", params={"q": "python backend internship", "type": "Internship"}).json()["jobs"]
    assert r and all(j["type"] == "Internship" for j in r)

def test_recommend_scores_and_gaps():
    d = c.post("/api/recommend", files={"file": ("r.txt", RESUME)}).json()
    assert "java" in d["profile"]["skills"] and d["jobs"][0]["score"] >= d["jobs"][-1]["score"]
    assert "missing" in d["jobs"][0]

def test_explain_and_chat():
    d = c.post("/api/recommend", files={"file": ("r.txt", RESUME)}).json()
    assert c.post("/api/explain", json={"profile": d["profile"], "job_id": d["jobs"][0]["id"]}).json()["text"]
    assert c.post("/api/chat", json={"question": "which role needs least experience", "profile": d["profile"]}).json()["jobs"]

def test_gemini_request_shape(monkeypatch):
    import io, json, llm
    seen = {}
    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): pass
    def fake(req, timeout=0):
        seen["url"], seen["key"], seen["body"] = req.full_url, req.headers["X-goog-api-key"], json.loads(req.data)
        return R(json.dumps({"candidates": [{"content": {"parts": [{"text": "ok answer"}]}}]}).encode())
    monkeypatch.setenv("GEMINI_API_KEY", "k"); monkeypatch.setattr(llm.urllib.request, "urlopen", fake)
    assert llm.chat("hi", [], [{"role": "user", "content": "x"}, {"role": "assistant", "content": "y"}]) == "ok answer"
    assert seen["key"] == "k" and ":generateContent" in seen["url"] and seen["body"]["contents"][-1]["role"] == "user"
