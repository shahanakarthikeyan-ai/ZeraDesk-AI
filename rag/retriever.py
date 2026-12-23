"""
Bilingual RAG Retriever for Zera Desk AI / TeleAssist.

Mirrors the paper's RAG pipeline (Section: Retrieval-Augmented Generation Pipeline):
  - Knowledge base of bilingual (English / Tamil) FAQ pairs
  - Embedding + cosine similarity retrieval of top-k matches
  - Confidence-based fallback when similarity < threshold (default 0.65)

Implementation note: the paper specifies intfloat/multilingual-e5-small +
ChromaDB for production use. Downloading that embedding model requires
internet access to Hugging Face Hub, which isn't available in every
deployment environment. This retriever therefore uses scikit-learn TF-IDF
vectorization (per language) as a fully offline, dependency-light stand-in
that preserves the same interface and fallback behaviour. Swapping in a
real embedding model only requires replacing `_vectorize()` /
`retrieve()` in this file -- see README.md "Upgrading the RAG pipeline".
"""
import json
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

FAQ_PATH = os.path.join(os.path.dirname(__file__), "faq_data.json")

TAMIL_RANGE = re.compile(r"[\u0B80-\u0BFF]")


def detect_language(text: str) -> str:
    """Very lightweight language detector: Tamil unicode block vs. English."""
    return "ta" if TAMIL_RANGE.search(text or "") else "en"


class FAQRetriever:
    def __init__(self, faq_path: str = FAQ_PATH, similarity_threshold: float = 0.30):
        with open(faq_path, "r", encoding="utf-8") as f:
            self.faqs = json.load(f)

        # threshold tuned for TF-IDF cosine similarity (bag-of-words),
        # which sits in a different numeric range than dense embedding
        # cosine similarity. The paper's 0.65 threshold assumes dense
        # embeddings; this is the calibrated equivalent for TF-IDF.
        self.similarity_threshold = similarity_threshold

        self.corpus_en = [f["question_en"] for f in self.faqs]
        self.corpus_ta = [f["question_ta"] for f in self.faqs]

        self.vec_en = TfidfVectorizer(lowercase=True)
        self.matrix_en = self.vec_en.fit_transform(self.corpus_en)

        # Tamil is agglutinative (suffixes attach to word stems), so
        # word-level tokenization badly under-matches queries and FAQ
        # entries that share a stem but differ in suffix (e.g. "இருப்பு"
        # vs "இருப்பை"). Character n-grams are far more robust here
        # without requiring a Tamil stemmer/lemmatizer.
        self.vec_ta = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(2, 4))
        self.matrix_ta = self.vec_ta.fit_transform(self.corpus_ta)

    def retrieve(self, query: str, top_k: int = 3, category: str | None = None):
        lang = detect_language(query)
        vec, matrix = (self.vec_ta, self.matrix_ta) if lang == "ta" else (self.vec_en, self.matrix_en)

        query_vec = vec.transform([query])
        sims = cosine_similarity(query_vec, matrix)[0]

        ranked_idx = sims.argsort()[::-1]

        results = []
        for idx in ranked_idx:
            faq = self.faqs[idx]
            if category and faq["category"].lower() != category.lower():
                continue
            results.append({
                "id": faq["id"],
                "category": faq["category"],
                "question": faq[f"question_{lang}"],
                "answer": faq[f"answer_{lang}"],
                "score": float(sims[idx]),
            })
            if len(results) >= top_k:
                break

        top_score = results[0]["score"] if results else 0.0
        confident = top_score >= self.similarity_threshold

        return {
            "language": lang,
            "results": results,
            "top_score": top_score,
            "confident": confident,
        }


_retriever_instance = None


def get_retriever() -> FAQRetriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = FAQRetriever()
    return _retriever_instance
