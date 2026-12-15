# Modül 4: Veri Boru Hatları, CDC ve Orkestrasyon

> *"Ham veri ile karar mekanizması arasındaki köprü olan veri boru hatları, yazılım mühendisliğinin titizliği ile inşa edilmelidir."* — **Joe Reis**

Bu modül, veriyi kaynak sistemlerden güvenilir, eşgüçlü (idempotent) ve kesintisiz şekilde analitik katmana taşıma ve dönüştürme mimarilerini ele alır.

---

## 1. ETL'den ELT'ye ve Medallion Mimarisine Geçiş

Modern bulut veri ambarları ve Lakehouse motorlarının hesaplama gücü arttıkça, veriyi önce ham haliyle yükleyip (**Extract -> Load**) sonra hedef sistemde dönüştürme (**Transform**) yaklaşımı (ELT) standart haline geldi.

```mermaid
flowchart LR
    SRC["Kaynak Sistemler\n(OLTP, API, Kafka, IoT)"] --> B["🥉 Bronze (Raw)\nDeğişmez, Append-Only Ham Veri"]
    B --> S["🥈 Silver (Cleaned)\nTemizlenmiş, Tekilleştirilmiş,\nŞema Doğrulanmış"]
    S --> G["🥇 Gold (Curated)\nİş Metrikleri, Star Schema,\nML Feature & RAG Katmanı"]
```

---

## 2. Modern Dönüşüm Katmanı: dbt (Data Build Tool)

**dbt**, SQL dönüşümlerine yazılım mühendisliği disiplinini getirir:
- **Modülerlik ve DAG:** `{{ ref('stg_orders') }}` makrosu ile modeller arası bağımlılık grafiği otomatik çıkarılır.
- **Katmanlama:** `staging/` (kaynak temizliği) -> `intermediate/` (iş mantığı) -> `marts/` (tüketim tabloları).
- **Incremental Models:** Milyarlarca satırlık tabloyu her gün baştan hesaplamak yerine yalnızca yeni/değişen kayıtları işler.
- **Snapshots:** Kaynak tablolardan otomatik olarak SCD Type 2 tarihçe tabloları üretir.
- **Testler & Dokümantasyon:** `unique`, `not_null`, `relationships`, `accepted_values` testleri CI/CD hattında otomatik koşar.

---

## 3. Change Data Capture (CDC) ve WAL Mimarisi

Kaynak veritabanına (PostgreSQL, MySQL) her 5 dakikada bir `SELECT * FROM orders WHERE updated_at > ...` sorgusu atmak (Polling):
- Operasyonel veritabanını yorar,
- `DELETE` işlemlerini yakalayamaz,
- Ara güncellemeleri kaçırır.

**Log-Based CDC (Debezium):**
Veritabanının kendi **Write-Ahead Log (WAL / Binlog)** dosyasını okur. Operasyonel tablolara sorgu yükü bindirmeden her `INSERT`, `UPDATE` ve `DELETE` işlemini milisaniyeler içinde Kafka'ya olay olarak aktarır.

> 🛠️ **Uygulama:** PostgreSQL + Debezium + Kafka ile sıfır kesintili CDC hattı kurmak için [Lab 02: Zero-Downtime CDC Pipeline](../labs/02-zero-downtime-cdc-pipeline/README.md) projesine göz atın.

---

## 4. Orkestrasyon Araçları Karşılaştırması

| Özellik | Apache Airflow | Dagster | Prefect |
| :--- | :--- | :--- | :--- |
| **Temel Soyutlama** | Task-centric (DAG) | Asset-centric (Software-Defined Assets) | Dinamik Python Flow & Task |
| **Veri Farkındalığı** | Düşük (XCom sınırlı) | Çok yüksek (Veri varlıkları, şema, lineage) | Orta |
| **Yerel Test & Geliştirme** | Orta (Docker ağırlıklı) | Çok güçlü (Birim test dostu) | Çok güçlü (Pythonic) |
| **Ekosistem** | En geniş olgun ekosistem | Hızla büyüyen modern veri yığını | Veri + ML iş akışları |

---

## 5. Üretim Sınıfı Hata Toleransı Tasarımı

1. **Idempotency (Eşgüçlülük):**
   - `INSERT` yerine `MERGE / UPSERT` veya `DELETE WHERE partition_date = X; INSERT ...` deseni kullanın.
   - Deterministik tekil anahtar (Surrogate Key / Event Hash) ile mükerrer kayıtları önleyin.
2. **Dead Letter Queue (DLQ):**
   - Şeması bozuk veya işlenemeyen tek bir kayıt tüm akışı (pipeline) durdurmamalıdır. Hatalı kayıtlar, hata nedeni ve zaman damgasıyla birlikte DLQ'ya yönlendirilir.
3. **Exponential Backoff + Jitter:**
   - Dış API veya veritabanı geçici olarak yanıt vermezse sabit aralıklarla değil, üstel artan ve rastgele sapmalı (jitter) sürelerle tekrar deneyin.
4. **Backfilling Stratejisi:**
   - İş mantığı değiştiğinde son 6 ayı yeniden hesaplamak için pipeline tarih parametresi (`logical_date`) alabilmeli ve geçmiş dönemleri paralel/güvenli çalıştırabilmelidir.

---

## ✅ Kendini Sına

1. Neden `updated_at` kolonu ile yapılan periyodik polling, `DELETE` işlemlerini yakalamakta başarısız olur? Log-based CDC bunu nasıl çözer?
2. Bir günlük batch pipeline'ı hata nedeniyle aynı gün içinde 3 kez çalıştırıldı. Tabloda aynı siparişlerin 3'er kez görünmemesi için nasıl bir yazma stratejisi kurarsınız?
3. Task-tabanlı (Airflow) ve Asset-tabanlı (Dagster) orkestrasyon arasındaki temel zihinsel model farkı nedir?
