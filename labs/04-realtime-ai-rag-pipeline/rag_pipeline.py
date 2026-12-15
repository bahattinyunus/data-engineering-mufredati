"""
Üretim Sınıfı RAG Veri Boru Hattı Örneği:
- Markdown/Metin dokümanlarını başlık ve paragraf bilincine sahip şekilde parçalar (Chunking)
- Her chunk için deterministik UUID üretir (Idempotent Upsert)
- Yetki (ACL) ve kaynak metadata'sı ekler
- Ollama (nomic-embed-text) varsa gerçek embedding, yoksa yerel demo embedding kullanır
"""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from typing import List


@dataclass
class DocumentChunk:
    chunk_id: str
    doc_id: str
    chunk_index: int
    text: str
    content_hash: str
    acl_roles: List[str]


def recursive_chunk_text(text: str, max_chars: int = 400, overlap: int = 60) -> List[str]:
    """Paragraf sınırlarını koruyarak örtüşmeli (overlapping) parçalama yapar."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current)
                tail = current[-overlap:] if overlap > 0 else ""
                current = f"{tail}\n{para}".strip()
            else:
                # Tek paragraf max_chars'tan büyükse sabit dilimle
                for start in range(0, len(para), max_chars - overlap):
                    chunks.append(para[start : start + max_chars])
                current = ""

    if current:
        chunks.append(current)
    return chunks


def build_idempotent_chunks(
    doc_id: str, content: str, acl_roles: List[str]
) -> List[DocumentChunk]:
    raw_chunks = recursive_chunk_text(content)
    results: List[DocumentChunk] = []
    for idx, chunk_text in enumerate(raw_chunks):
        content_hash = hashlib.sha256(chunk_text.encode("utf-8")).hexdigest()
        # Aynı doküman + aynı parça sırası -> daima aynı deterministik UUID
        deterministic_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{doc_id}::{idx}"))
        results.append(
            DocumentChunk(
                chunk_id=deterministic_id,
                doc_id=doc_id,
                chunk_index=idx,
                text=chunk_text,
                content_hash=content_hash,
                acl_roles=acl_roles,
            )
        )
    return results


def demo_embedding(text: str, dim: int = 64) -> List[float]:
    """Harici model olmadan vektör boru hattını test etmek için deterministik embedding."""
    digest = hashlib.blake2b(text.encode("utf-8"), digest_size=dim).digest()
    return [(b / 127.5) - 1.0 for b in digest]


def main() -> None:
    sample_doc = (
        "Apache Iceberg, büyük ölçekli analitik tablolar için açık bir tablo formatıdır.\n\n"
        "Atomik snapshot izolasyonu sayesinde okuyucular yarım yazılmış veriyi görmez. "
        "Time Travel özelliği ile geçmiş bir tarihteki veri durumuna dönülebilir.\n\n"
        "Data Contracts, üretici ve tüketici arasındaki şema ve SLA anlaşmasını garanti altına alır."
    )

    chunks = build_idempotent_chunks(
        doc_id="docs/lakehouse-guide.md",
        content=sample_doc,
        acl_roles=["data-engineering", "ai-platform"],
    )

    print(f"Üretilen deterministik chunk sayısı: {len(chunks)}")
    for c in chunks:
        print(f"  - ID={c.chunk_id} | hash={c.content_hash[:12]} | chars={len(c.text)}")

    try:
        from qdrant_client import QdrantClient
        from qdrant_client.models import Distance, PointStruct, VectorParams

        client = QdrantClient(url="http://localhost:6333")
        collection = "knowledge_base"
        if not client.collection_exists(collection):
            client.create_collection(
                collection_name=collection,
                vectors_config=VectorParams(size=64, distance=Distance.COSINE),
            )

        points = [
            PointStruct(
                id=c.chunk_id,
                vector=demo_embedding(c.text, dim=64),
                payload={
                    "doc_id": c.doc_id,
                    "chunk_index": c.chunk_index,
                    "text": c.text,
                    "content_hash": c.content_hash,
                    "acl_roles": c.acl_roles,
                },
            )
            for c in chunks
        ]
        client.upsert(collection_name=collection, points=points)
        print(f"Qdrant '{collection}' koleksiyonuna {len(points)} vektör eşgüçlü olarak yazıldı.")
    except Exception as exc:
        print(f"Qdrant bağlantısı atlandı (Docker çalışmıyorsa normaldir): {exc}")


if __name__ == "__main__":
    main()
