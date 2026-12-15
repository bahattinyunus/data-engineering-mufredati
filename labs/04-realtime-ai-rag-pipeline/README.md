# Lab 04: Real-Time AI RAG Veri Boru Hattı

Bu laboratuvarda, değişen dokümanları algılayıp **deterministik içerik hash'i** ile yalnızca değişen parçaları güncelleyen, **Qdrant** vektör veritabanına eşgüçlü (idempotent) upsert yapan ve eski (stale) vektörleri temizleyen üretim sınıfı bir RAG veri hattı kuruyoruz.

## Mimari

```mermaid
flowchart LR
    DOCS["Doküman Dizini / Akış"] --> HASH["SHA-256 İçerik Özeti\n(Değişiklik Tespiti)"]
    HASH --> CHUNK["Recursive Text Chunker\n+ Metadata & ACL"]
    CHUNK --> EMB["Embedding Üretici\n(Ollama / Deterministik Fallback)"]
    EMB --> QDRANT["Qdrant Vektör DB\nIdempotent Upsert"]
```

## Kurulum ve Çalıştırma

1. Qdrant'ı başlatın:
   ```bash
   cd labs/04-realtime-ai-rag-pipeline
   docker compose up -d
   ```

2. Bağımlılıkları kurun ve pipeline'ı çalıştırın:
   ```bash
   pip install -r requirements.txt
   python rag_pipeline.py
   ```
