import os
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

class Index:
    """Hybrid retrieval: keyword (TF-IDF) + semantic (embeddings), merged with Reciprocal Rank Fusion."""
    def __init__(self, jobs):
        docs = [f'{j["title"]}. {" ".join(j["skills"])}. {j["desc"]}' for j in jobs]
        self.tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.X = self.tfidf.fit_transform(docs)
        self.mode, self.E = "tfidf-lsa", None
        if os.getenv("USE_EMBEDDINGS", "1") == "1":
            try:
                from sentence_transformers import SentenceTransformer
                m = SentenceTransformer(os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5"))
                self.encode = lambda t: m.encode(t, normalize_embeddings=True)
                self.E, self.mode = self.encode(docs), "embeddings"
            except Exception:
                self.E = None
        if self.E is None:  # offline fallback: latent semantic analysis over TF-IDF
            svd = TruncatedSVD(min(64, self.X.shape[0] - 1), random_state=0)
            self.E = normalize(svd.fit_transform(self.X))
            self.encode = lambda t: normalize(svd.transform(self.tfidf.transform(t)))

    def rank(self, query, idx, k=60):
        """Returns [(job_index, rrf_score, semantic_relevance 0..1)] best first, over candidate indices idx."""
        if not idx: return []
        kw = cosine_similarity(self.tfidf.transform([query]), self.X[idx])[0]
        sem = self.E[idx] @ self.encode([query])[0]
        rel = (sem - sem.min()) / (sem.max() - sem.min() + 1e-9)
        rk = lambda v: {i: r for r, i in enumerate(np.argsort(-v))}
        a, b = rk(kw), rk(sem)
        out = [(idx[i], 1 / (k + a[i]) + 1 / (k + b[i]), float(rel[i])) for i in range(len(idx))]
        return sorted(out, key=lambda x: -x[1])
