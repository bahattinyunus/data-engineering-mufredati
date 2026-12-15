# Modül 6: Post-AI Veri Mühendisliği ve Vektör Sistemleri

> *"Yapay zeka çağında modeller metalaşıyor (commoditize); rekabet avantajını belirleyen tek şey, o modelleri besleyen tescilli ve temiz veri akışlarıdır."* — **Andrew Ng**

Geleneksel veri mühendisliği yalnızca yapısal tabloları (SQL) işlerken, Post-AI çağında veri mühendisi **PDF, kod, ses, video ve gerçek zamanlı olay akışlarını** büyük dil modellerinin (LLM) ve makine öğrenmesi modellerinin güvenilir belleğine dönüştüren mimardır.

---

## 1. Yapısal Olmayan Verilerin (Unstructured Data) İşlenmesi

LLM'lere beslenen verinin kalitesi, modelin halüsinasyon oranını doğrudan belirler (**Garbage In, Hallucination Out**):
- **Ayrıştırma (Parsing):** PDF tabloları, çok sütunlu dokümanlar, OCR ve layout-aware parser'lar (Docling, Unstructured, PyMuPDF).
- **Tekilleştirme (Deduplication):**
  - *Exact Dedup:* SHA-256 içerik özeti ile birebir aynı dokümanları eleme.
  - *Near-Dedup:* **MinHash + LSH (Locality-Sensitive Hashing)** ile %90+ benzer dokümanları büyük ölçekte ayıklama.
- **Temizleme:** PII maskeleme, boilerplate (header/footer/navigasyon) temizliği, dil tespiti.

---

## 2. Üretim Sınıfı RAG Veri Boru Hatları

```mermaid
flowchart LR
    DOC["Kaynak Dokümanlar\n(Wiki, PDF, Kod, Slack)"] --> CHG["Değişiklik Tespiti\n(Content Hash / CDC)"]
    CHG --> PARSE["Ayrıştırma &\nSemantic Chunking"]
    PARSE --> META["Metadata Zenginleştirme\n(Kaynak, Tarih, Yetki/ACL)"]
    META --> EMB["Embedding Modeli"]
    EMB --> VDB["Vektör DB (Qdrant / pgvector)\nIdempotent Upsert + Stale Delete"]
```

### Chunking (Parçalama) Stratejileri
- **Fixed-Size + Overlap:** Hızlıdır ama cümle/bağlam ortasından bölebilir.
- **Recursive Character / Markdown-Aware:** Başlık, paragraf ve kod bloklarını koruyarak böler.
- **Semantic Chunking:** Cümleler arası embedding benzerliği düştüğünde yeni chunk başlatır.
- **Parent-Child Retrieval:** Küçük chunk'lar ile hassas arama yapıp LLM'e daha geniş üst paragrafı (Parent) verir.

### Kritik Üretim Gereksinimleri
1. **Eşgüçlü Senkronizasyon (Incremental Sync):** Bir doküman güncellendiğinde eski chunk'lar silinmeli (stale vector cleanup), yeni chunk'lar deterministik ID ile güncellenmelidir.
2. **Yetki Bilinçli Arama (ACL-Aware Retrieval):** Kullanıcının görme yetkisi olmayan bir İK dokümanı RAG aramasında asla dönmemelidir; doküman yetkileri metadata filtresi olarak indekslenir.
3. **Hibrit Arama (Hybrid Search):** Yoğun vektör (Dense Semantic) + Seyrek anahtar kelime (**BM25 / SPLADE**) + **Reranker (Cross-Encoder)** birleşimi, salt vektör aramasına göre isabet oranını belirgin biçimde artırır.

> 🛠️ **Uygulama:** Otomatik parçalama, deterministik hash ve vektör güncelleme hattı için [Lab 04: Real-Time AI RAG Pipeline](../labs/04-realtime-ai-rag-pipeline/README.md) projesine göz atın.

---

## 3. Vektör Veritabanları ve ANN İndeksleme Algoritmaları

Milyonlarca 1536 boyutlu vektörde tam tarama (**Exact k-NN**) $O(N \cdot D)$ maliyetiyle çok yavaştır. Bu nedenle **Approximate Nearest Neighbor (ANN)** indeksleri kullanılır:

| Algoritma | Çalışma Prensibi | Güçlü Yönü | Ödünleşim |
| :--- | :--- | :--- | :--- |
| **HNSW** (Hierarchical Navigable Small World) | Çok katmanlı yakınlık grafı | Çok yüksek sorgu hızı ve recall | Yüksek RAM tüketimi |
| **IVF** (Inverted File Index) | Vektör uzayını K-Means ile kümelere böler | Düşük bellek maliyeti | Küme sınırı kaybı (`nprobe` ayarı gerekir) |
| **PQ / Scalar Quantization** | Float32 vektörleri Int8/Binary sıkıştırır | 4x - 32x bellek tasarrufu | Hafif hassasiyet (recall) kaybı |

---

## 4. Feature Store ve Training-Serving Skew

Makine öğrenmesinde en sık yaşanan üretim felaketi **Training-Serving Skew**'dur: Eğitim sırasında SQL ile hesaplanan özellik (örn. *"kullanıcının son 7 gündeki işlem ortalaması"*), canlı (online) çıkarım sırasında Python kodunda farklı hesaplanır veya gelecekten veri sızdırır (**Data Leakage**).

- **Offline Store (Parquet / Iceberg / BigQuery):** Geçmişe dönük **Point-in-Time (As-Of) Join** ile zamansal sızıntı olmadan eğitim seti üretir.
- **Online Store (Redis / DynamoDB):** Canlı çıkarım için tekil anahtar üzerinden < 10 ms gecikme ile en güncel özellikleri sunar.
- **Tek Tanım (Single Source of Truth):** Feast / Tecton gibi sistemlerde özellik mantığı tek bir yerde tanımlanır, hem offline hem online katmana senkronize edilir.

---

## ✅ Kendini Sına

1. Neden sadece vektör (semantic) arama, ürün kodu (`SKU-99412`) veya hata kodu (`ERR_504`) içeren sorgularda zayıf kalır? Nasıl çözülür?
2. Bir RAG sisteminde kaynak doküman silindiğinde vektör veritabanında temizlik yapılmazsa ne olur?
3. Point-in-Time Join nedir ve ML modellerinde veri sızıntısını (Data Leakage) nasıl önler?
