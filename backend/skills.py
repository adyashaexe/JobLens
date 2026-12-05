import re
ALIASES = {"reactjs": "react", "react.js": "react", "nodejs": "node", "node.js": "node", "expressjs": "node",
           "ml": "machine learning", "js": "javascript", "ts": "typescript", "springboot": "spring boot", "spring": "spring boot",
           "postgres": "sql", "postgresql": "sql", "mysql": "sql", "k8s": "kubernetes", "amazon web services": "aws",
           "natural language processing": "nlp", "computer vision": "opencv", "powerbi": "power bi", "cpp": "c++", "pytorch lightning": "pytorch"}
TAXONOMY = set("""python java javascript typescript react node flask fastapi django spring boot sql mongodb docker kubernetes aws
gcp azure terraform linux git kafka redis machine learning deep learning pytorch tensorflow nlp opencv pandas numpy excel power bi
tableau statistics fpga verilog vhdl embedded c c++ rtos security networking siem figma css html prototyping user research twilio
microservices problem solving""".split()) | {"spring boot", "machine learning", "deep learning", "power bi", "user research", "problem solving"}
TAXONOMY -= {"spring", "boot", "machine", "learning", "deep", "power", "bi", "user", "research", "problem", "solving"}

def _pat(s): return rf"(?<![a-z0-9+#]){re.escape(s)}(?![a-z0-9+#])"

def normalize(text):
    t = text.lower()
    for a, s in sorted(ALIASES.items(), key=lambda x: -len(x[0])):
        t = re.sub(_pat(a), s, t)
    return t

def find_skills(text):
    t = normalize(text)
    return sorted(s for s in TAXONOMY if re.search(_pat(s), t))
