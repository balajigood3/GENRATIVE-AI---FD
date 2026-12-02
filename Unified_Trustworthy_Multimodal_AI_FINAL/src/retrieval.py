"""Hybrid lexical + optional local sentence-transformer retrieval and reranking."""
from __future__ import annotations
import math, re
from collections import Counter
from ingestion import chunk_text
from rag import tokens

class HybridRetriever:
    def __init__(self, embedding_model: str = ""):
        self.items=[]
        self.embedding_model=embedding_model
        self._model=None
    def add(self, source: str, text: str):
        for i, chunk in enumerate(chunk_text(text, 850, 120)):
            self.items.append({"source":source,"chunk_id":i,"text":chunk,"tokens":tokens(chunk),"embedding":None})
    def _embed(self, texts):
        if not self.embedding_model: return None
        try:
            if self._model is None:
                from sentence_transformers import SentenceTransformer
                self._model=SentenceTransformer(self.embedding_model, device="cpu")
            return self._model.encode(texts, normalize_embeddings=True).tolist()
        except Exception:
            return None
    def retrieve(self, query: str, k: int=6):
        if not self.items: return []
        q=Counter(tokens(query)); qnorm=math.sqrt(sum(v*v for v in q.values())) or 1
        lexical=[]
        for item in self.items:
            d=Counter(item["tokens"]); denom=math.sqrt(sum(v*v for v in d.values())) or 1
            overlap=sum(min(v,d[t]) for t,v in q.items())
            lexical.append(overlap/(qnorm*denom))
        qvec=self._embed([query])
        dvec=self._embed([x["text"] for x in self.items]) if qvec else None
        results=[]
        for idx,item in enumerate(self.items):
            ls=lexical[idx]
            semantic=0.0
            if qvec and dvec:
                semantic=max(0.0,sum(a*b for a,b in zip(qvec[0],dvec[idx])))
            # Reciprocal-style blend; lexical retrieval remains available offline.
            score=0.55*ls+0.45*semantic if dvec else ls
            if score>0:
                results.append({"source":item["source"],"chunk_id":item["chunk_id"],
                                "text":item["text"],"score":round(score,5),
                                "lexical_score":round(ls,5),"semantic_score":round(semantic,5)})
        return sorted(results,key=lambda x:x["score"],reverse=True)[:k]
