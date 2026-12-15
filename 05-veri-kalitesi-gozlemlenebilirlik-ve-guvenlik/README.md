# Modül 5: Veri Kalitesi, Gözlemlenebilirlik ve Yönetişim (Governance)

> *"Ölçemediğiniz şeyi yönetemezsiniz; kaynağını bilmediğiniz veriye ise asla güvenemezsiniz."* — **Veri Yönetişimi İlkesi**

Üretim sistemlerindeki en tehlikeli hatalar "kırmızı alarm veren çökmeler" değil, **sessiz veri bozulmalarıdır (Silent Data Corruption)**. Bu modül, veriye olan güveni mühendislik düzeyinde garanti altına alma yöntemlerini inceler.

---

## 1. Veri Sözleşmeleri (Data Contracts)

Üretici ekip (ör. Backend servisi) `price` kolonunu `INT` (kuruş) yerine `DECIMAL` (TL) yaptığında, downstream analitik ve ML modelleri sessizce 100 kat yanlış sonuç üretir.

**Data Contract**, üretici ile tüketici arasındaki makine tarafından doğrulanabilir (CI/CD + Runtime) anlaşmadır:
- **Şema (Schema):** Alan adları, tipler, zorunluluk (nullable/non-null).
- **Semantik:** Birimler (USD/TRY, UTC zaman damgası), geçerli enum değerleri.
- **SLA / SLO:** Veri tazeliği (örn. en fazla 5 dk gecikme), eksiksizlik oranı.
- **Sahiplik (Ownership):** Hata durumunda sorumlu ekip ve iletişim kanalı.

```yaml
# Örnek Data Contract (ODCS - Open Data Contract Standard)
dataset: orders_events
version: 1.2.0
owner: checkout-platform-team
sla:
  freshness_minutes: 5
  completeness_ratio: 0.999
schema:
  - name: order_id
    type: string
    unique: true
    nullable: false
  - name: amount_minor_units
    type: integer
    min: 0
    description: "Kuruş cinsinden sipariş tutarı (negatif olamaz)"
```

---

## 2. Veri Gözlemlenebilirliğinin 5 Sütunu (Data Observability)

| Sütun | Ne Ölçer? | Örnek Anomali |
| :--- | :--- | :--- |
| **1. Freshness (Tazelik)** | Tablo en son ne zaman güncellendi? | Günlük tablo 08:00'de dolmalıydı, 09:30'da hâlâ eski. |
| **2. Volume (Hacim)** | Satır sayısı beklenen aralıkta mı? | Normalde günde 1M satır gelirken bugün 12 bin satır geldi. |
| **3. Schema (Şema)** | Kolon eklendi, silindi veya tipi değişti mi? | `discount_rate` kolonu aniden `STRING` oldu. |
| **4. Distribution (Dağılım)** | Değerlerin istatistiksel dağılımı kaydı mı? | `null` oranı %1'den %42'ye fırladı (Data Drift). |
| **5. Lineage (Soykütüğü)** | Bu veri nereden geldi, hangi rapor/modeli etkiliyor? | `stg_payments` bozulursa 14 dashboard ve 2 ML modeli etkilenir. |

---

## 3. Otomatik Veri Testi ve Circuit Breaker Deseni

- **Write-Audit-Publish (WAP) Deseni:**
  1. **Write:** Yeni veriyi önce geçici bir branch/staging tablosuna yaz (Apache Iceberg / Nessie branch ile sıfır kopya).
  2. **Audit:** dbt tests, Soda veya Great Expectations ile kalite kurallarını koş.
  3. **Publish:** Tüm testler geçerse atomik olarak üretim tablosuna yayınla; geçmezse **Circuit Breaker** devreye girer ve kirli verinin üretime sızmasını engeller.

---

## 4. Data Lineage (Veri Soykütüğü) ve OpenLineage

```mermaid
flowchart LR
    PG["PostgreSQL\norders"] -->|Debezium| K["Kafka\norders.cdc"]
    K -->|Spark/Iceberg| BR["bronze.orders"]
    BR -->|dbt| SL["silver.orders"]
    SL -->|dbt| GL["gold.daily_revenue"]
    GL --> BI["BI Dashboard"]
    GL --> ML["Churn Modeli"]
```

**OpenLineage** standardı, Spark, Airflow, dbt ve Flink gibi farklı araçların çalışma zamanı metaverilerini ortak bir formatta (Marquez, DataHub, OpenMetadata) toplayarak uçtan uca etki analizi (Impact Analysis) sağlar.

---

## 5. Güvenlik, Regülasyon (KVKK / GDPR) ve FinOps

- **PII Yönetimi:** T.C. Kimlik No, e-posta, telefon gibi kişisel veriler Bronze katmandan itibaren tespit edilmeli; analitik katmanlarda **Maskeleme**, **Tokenizasyon** veya **Kriptografik Hash + Salt** uygulanmalıdır.
- **Unutulma Hakkı (Right to be Forgotten):** Değişmez (Immutable) Data Lake'lerde tekil kullanıcı silme talepleri Apache Iceberg `DELETE` (Merge-on-Read / Copy-on-Write) veya **Crypto-Shredding** (kullanıcıya özel şifreleme anahtarını imha etme) ile çözülür.
- **Erişim Kontrolü:**
  - **RBAC:** Rol bazlı (Analist, Veri Mühendisi, Yönetici).
  - **ABAC:** Öznitelik bazlı (satır/kolon seviyesi güvenlik - örn. sadece kendi bölgesinin verisini görme).
- **FinOps:** Partition pruning, Z-Order / Clustering, otomatik küme kapatma (auto-suspend) ve soğuk veriyi ucuz depolama katmanlarına (S3 Glacier) taşıma.

---

## ✅ Kendini Sına

1. Write-Audit-Publish (WAP) deseni, kirli verinin üretim dashboard'larına ulaşmasını nasıl önler?
2. Crypto-Shredding nedir ve değişmez (append-only) log/yedeklerde KVKK "unutulma hakkı" gereksinimini nasıl çözer?
3. Bir pipeline'ın "yeşil (SUCCESS)" bitmesine rağmen iş biriminin yanlış sayılar görmesini engellemek için hangi gözlemlenebilirlik kontrollerini eklersiniz?
