# Modül 2: Veri Modelleme ve Depolama Mimarileri

> *"Veri ambarı sadece bir teknoloji yığını değil, bir kurumun geçmişini ve bugününü tutarlı biçimde sorgulayabilme disiplinidir."* — **Ralph Kimball**

Veri mühendisliğinde en pahalı hatalar genellikle yanlış seçilen araçlardan değil, **kötü modellenmiş veriden** kaynaklanır. Bu modül, iş süreçlerini analitik ve ölçeklenebilir veri modellerine dönüştürme sanatını ve modern Open Lakehouse mimarisini ele alır.

---

## 1. OLTP vs OLAP İş Yükleri

| Özellik | OLTP (Operasyonel) | OLAP (Analitik) |
| :--- | :--- | :--- |
| **Amaç** | Günlük iş işlemleri (sipariş, ödeme) | Karar destek, BI, ML/AI eğitimi |
| **Erişim Deseni** | Çok sayıda küçük okuma/yazma | Az sayıda devasa tarama ve agregasyon |
| **Normalizasyon** | 3NF (Yazma tutarlılığı için) | Denormalize (Star Schema, OBT) |
| **Gecikme Beklentisi** | Milisaniye | Saniye - Dakika |
| **Örnek Sistemler** | PostgreSQL, MySQL, CockroachDB | Snowflake, BigQuery, ClickHouse, Iceberg |

---

## 2. Boyutsal Modelleme (Dimensional Modeling)

### Kimball Yaklaşımı (Star & Snowflake Schema)
İş süreçlerini **Olgu (Fact)** ve **Boyut (Dimension)** tablolarına ayırır:
- **Fact Tablosu:** Ölçülebilir olayları ve metrikleri tutar (örn. `fct_orders`: `order_id`, `customer_key`, `product_key`, `date_key`, `amount`, `quantity`).
- **Dimension Tablosu:** Olayların bağlamını (kim, ne, nerede, ne zaman) tutar (örn. `dim_customer`, `dim_product`, `dim_date`).

```mermaid
erDiagram
    FCT_ORDERS ||--o{ DIM_CUSTOMER : "customer_key"
    FCT_ORDERS ||--o{ DIM_PRODUCT : "product_key"
    FCT_ORDERS ||--o{ DIM_DATE : "date_key"
    FCT_ORDERS {
        bigint order_id PK
        bigint customer_key FK
        bigint product_key FK
        int date_key FK
        decimal total_amount
        int quantity
    }
    DIM_CUSTOMER {
        bigint customer_key PK
        string customer_id
        string city
        string segment
        date valid_from
        date valid_to
        boolean is_current
    }
```

### Slowly Changing Dimensions (SCD)
Bir müşterinin adresi veya segmenti değiştiğinde geçmişi nasıl saklarsınız?
- **SCD Type 1 (Overwrite):** Eski değerin üzerine yazılır. Tarihçe kaybolur.
- **SCD Type 2 (Add New Row):** Yeni bir satır eklenir (`valid_from`, `valid_to`, `is_current`). Analitik sistemlerde altın standarttır; geçmişteki siparişler o anki müşteri segmentiyle doğru eşleşir.
- **SCD Type 3 (Add Column):** `previous_city`, `current_city` gibi sınırlı geçmiş tutar.

### Inmon vs Kimball vs Data Vault 2.0
- **Inmon (Top-Down):** Önce kurumsal 3NF Enterprise Data Warehouse kurulur, sonra departman bazlı Data Mart'lar türetilir.
- **Kimball (Bottom-Up):** İş süreçlerinden başlanarak uyumlu (Conformed) boyutlarla Star Schema'lar kurulur.
- **Data Vault 2.0:** Regülasyonun yüksek olduğu büyük kurumlarda **Hub** (iş anahtarları), **Link** (ilişkiler) ve **Satellite** (zamanla değişen öznitelikler) yapısıyla tam denetlenebilirlik ve paralel yükleme sağlar.

---

## 3. Data Lakehouse ve Açık Tablo Formatları

Geleneksel Data Lake'ler (ham S3/HDFS + Parquet) **ACID işlem**, **güncelleme/silme**, **şema zorlaması** ve **küçük dosya (small files) yönetimi** konularında yetersizdi. **Open Table Formats** (Apache Iceberg, Delta Lake, Apache Hudi) nesne depolama üzerine bir metaveri katmanı ekleyerek Lakehouse mimarisini mümkün kıldı.

### Apache Iceberg İç Mimarisi

```mermaid
flowchart TD
    CAT["Iceberg Catalog\n(REST / Hive / Glue / Nessie)\nMevcut Metadata Pointer"] --> META["Metadata File (v2.metadata.json)\nŞema, Partition Spec, Snapshot Listesi"]
    META --> ML["Manifest List (snap-123.avro)\nSnapshot'a ait Manifest'ler ve Partition Aralıkları"]
    ML --> M1["Manifest File 1 (.avro)\nVeri dosyaları + Kolon Min/Max/Null İstatistikleri"]
    ML --> M2["Manifest File 2 (.avro)"]
    M1 --> D1["Data File 1 (.parquet)"]
    M1 --> D2["Data File 2 (.parquet)"]
    M2 --> D3["Data File 3 (.parquet)"]
```

**Apache Iceberg'i Öne Çıkaran Özellikler:**
1. **Atomik Snapshot İzolasyonu:** Okuyucular asla yarım yazılmış (dirty) veriyi görmez; yazma işlemi yeni bir metadata dosyası oluşturup katalog işaretçisini atomik olarak (Compare-and-Swap) günceller.
2. **Time Travel:** Her değişiklik yeni bir snapshot ürettiği için `SELECT * FROM orders VERSION AS OF 123456` ile geçmişe dönülebilir.
3. **Hidden Partitioning & Partition Evolution:** Kullanıcıların sorgularda ekstra partition kolonu filtrelemesine gerek kalmaz; tablo verisini yeniden yazmadan bölümleme stratejisi (örn. aylıktan günlüğe) değiştirilebilir.
4. **Schema Evolution:** Kolon ekleme, silme, yeniden adlandırma ve tip genişletme işlemleri dosya yeniden yazımı olmadan güvenli şekilde yapılır (kolonlar isimle değil, benzersiz Field ID ile izlenir).

> 🛠️ **Uygulama:** MinIO + Iceberg + DuckDB ile kendi Lakehouse ortamınızı kurmak için [Lab 03: Open Lakehouse Iceberg](../labs/03-open-lakehouse-iceberg/README.md) projesine göz atın.

---

## ✅ Kendini Sına

1. Bir e-ticaret sisteminde müşteri segmenti "Standard" iken "VIP" oldu. Geçen yılki "Standard" müşteri cirosunu bozmamak için hangi SCD tipini kullanırsınız?
2. Apache Iceberg'de bir kolonun adını değiştirmek neden eski Parquet dosyalarını bozmaz?
3. Nesne depolamada (S3/MinIO) milyonlarca 10 KB'lık küçük Parquet dosyası birikirse sorgu performansı neden çöker? Çözümü nedir (Compaction)?
