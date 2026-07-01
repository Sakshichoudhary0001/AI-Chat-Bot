import json
import re
from collections import Counter
from typing import List

from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.embedding import Embedding


class RAGService:
    def chunk_text(self, text: str, chunk_size: int = 600) -> List[str]:
        cleaned = re.sub(r"\s+", " ", text).strip()
        if not cleaned:
            return []
        return [cleaned[i : i + chunk_size] for i in range(0, len(cleaned), chunk_size)]

    def create_embedding_vector(self, text: str) -> List[float]:
        tokens = re.findall(r"\w+", text.lower())
        counts = Counter(tokens)
        vector = [0.0] * 16
        for token, count in counts.items():
            index = abs(hash(token)) % 16
            vector[index] += float(count)
        norm = sum(value * value for value in vector) ** 0.5 or 1.0
        return [round(value / norm, 6) for value in vector]

    def cosine_similarity(self, left: List[float], right: List[float]) -> float:
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = sum(value * value for value in left) ** 0.5
        right_norm = sum(value * value for value in right) ** 0.5
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return round(dot / (left_norm * right_norm), 6)

    def get_context_for_user(self, db: Session, user_id: int, prompt: str) -> str:
        prompt_vector = self.create_embedding_vector(prompt)
        rows = db.query(Embedding).join(Document).filter(Document.user_id == user_id).all()
        scored = []
        for row in rows:
            stored_vector = json.loads(row.embedding_vector)
            score = self.cosine_similarity(prompt_vector, stored_vector)
            scored.append((score, row.chunk_text))

        scored.sort(key=lambda item: item[0], reverse=True)
        top_chunks = [chunk for _, chunk in scored[:3] if _ > 0.0]
        return "\n\n".join(top_chunks)
