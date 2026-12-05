"""Fetch real jobs from Adzuna into jobs.json. Needs ADZUNA_APP_ID and ADZUNA_APP_KEY in .env.
Usage: python ingest_adzuna.py "python developer" "data analyst" "react developer" """
import json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path
from dotenv import load_dotenv
from skills import find_skills
load_dotenv()
ID, KEY, COUNTRY = os.environ["ADZUNA_APP_ID"], os.environ["ADZUNA_APP_KEY"], os.getenv("ADZUNA_COUNTRY", "in")
jobs, seen = [], set()
for what in sys.argv[1:] or ["python developer", "software intern", "data analyst"]:
    for page in (1, 2):
        qs = urllib.parse.urlencode({"app_id": ID, "app_key": KEY, "results_per_page": 50, "what": what, "content-type": "application/json"})
        with urllib.request.urlopen(f"https://api.adzuna.com/v1/api/jobs/{COUNTRY}/search/{page}?{qs}") as r:
            for x in json.load(r).get("results", []):
                if x["id"] in seen: continue
                seen.add(x["id"]); text = f'{x["title"]} {x["description"]}'
                m = re.search(r"(\d+)\+?\s*years", text.lower())
                t = "Internship" if "intern" in x["title"].lower() else {"full_time": "Full-time", "contract": "Contract"}.get(x.get("contract_time"), "Full-time")
                jobs.append({"id": len(jobs) + 1, "title": x["title"], "company": x["company"]["display_name"], "location": x["location"]["display_name"].split(",")[0],
                             "type": t, "exp": int(m.group(1)) if m else 0, "salary_min": round((x.get("salary_min") or 0) / 1e5), "salary_max": round((x.get("salary_max") or 0) / 1e5),
                             "skills": find_skills(text), "desc": x["description"][:500], "posted": x["created"][:10], "url": x["redirect_url"]})
Path(__file__).with_name("jobs.json").write_text(json.dumps(jobs, indent=1))
print(f"Saved {len(jobs)} jobs to jobs.json")
