# Modül 8: Otonom Veri Mühendisliği (Agentic Data Engineering)

> *"Geleceğin veri platformları sadece veriyi taşımayacak; kendi şemasını onaran, sorgularını optimize eden ve anomalileri otonom çözen yaşayan organizmalara dönüşecek."*

Bu son modül, veri mühendisliğinin ulaştığı en ileri sınırı — **Büyük Dil Modelleri (LLM) ve deterministik mühendislik korkulukları (Guardrails) ile desteklenen otonom veri sistemlerini** — inceler.

---

## 1. Otonom Veri Platformu Paradigması

Klasik veri platformlarında bir şema değişikliği veya gecikme yaşandığında insan mühendis gece 03:00'te uyanır, logları okur, SQL'i düzeltir ve backfill başlatır. **Agentic Data Engineering** yaklaşımında ise AI ajanları bu döngüyü kontrollü ve denetlenebilir biçimde üstlenir.

```mermaid
flowchart TD
    ERR["Pipeline Hatası / Anomali\n(Airflow / Dagster / Soda)"] --> DIAG["1. Teşhis Ajanı\nLogları, Git Diff ve Lineage'ı Okur"]
    DIAG --> PLAN["2. Çözüm Ajanı\nDüzeltme Kodu (dbt/SQL/Schema) +\nBirim Test Üretir"]
    PLAN --> SAND["3. İzole Sandbox\nIceberg Branch + WAP Testleri"]
    SAND -->|Testler Başarısız| DIAG
    SAND -->|Testler Başarılı| PR["4. Pull Request + İnsan Onayı\n(Human-in-the-Loop) veya\nDüşük Riskli Otomatik Merge"]
```

---

## 2. Kendi Kendini Onaran Veri Boru Hatları (Self-Healing Pipelines)

Bir ajana üretim veritabanında sınırsız yetki vermek felakete yol açar. Güvenli Self-Healing mimarisi 4 katmandan oluşur:
1. **Bağlam Toplama (Context Retrieval):** Hata stack trace'i, son commit'ler, ilgili dbt modeli, upstream/downstream OpenLineage grafiği ve Data Contract.
2. **Kısıtlı Aksiyon Alanı:** Ajan asla doğrudan üretim tablosunda `DROP/ALTER` çalıştırmaz; yalnızca izole bir Git dalında kod değişikliği ve izole bir veri dalında (Iceberg/Nessie branch) doğrulama yapabilir.
3. **Deterministik Doğrulama:** Üretilen düzeltme SQL linter (SQLFluff), şema testi, satır sayısı kıyaslaması ve maliyet tahmini (dry-run bytes scanned) engellerinden geçmek zorundadır.
4. **Kademeli Otonomi:** Düşük riskli işler (yeni opsiyonel kolon eklenmesi) otomatik PR ile ilerlerken, yüksek riskli değişiklikler (iş mantığı/metrik değişimi) insan onayına (HITL) düşer.

---

## 3. Güvenli Text-to-SQL Mimarileri (Guardrails)

Ham veritabanı şemasını doğrudan bir LLM'e verip *"Bana geçen ayın kârını getir"* demek üretimde başarısız olur:
- LLM hangi kolonun "net kâr" olduğunu bilemez,
- Yanlış `JOIN` ile satırları çarpar (Fan-out),
- Bölümlenmemiş devasa tabloyu tarayıp bulut faturasını patlatabilir,
- Prompt Injection ile yetkisiz verilere erişmeye çalışabilir.

**Üretim Sınıfı Text-to-SQL Mimarisi:**
1. **Semantik Katman (Semantic Layer — dbt MetricFlow / Cube):** İş metriklerinin (`net_revenue`, `active_users`) tek ve kesin tanımı. Ajan ham tablolar yerine onaylı metrikleri sorgular.
2. **AST Doğrulayıcı (SQLGlot):** Üretilen SQL çalıştırılmadan önce Soyut Sözdizimi Ağacı (AST) düzeyinde ayrıştırılır; `INSERT/UPDATE/DELETE/DROP` kesinlikle reddedilir, zorunlu `LIMIT` ve `partition_date` filtresi enjekte edilir.
3. **Maliyet ve Zaman Sınırı:** Dry-run ile taranacak veri boyutu (örn. max 5 GB) ve sorgu süresi (timeout) sınırlandırılır.
4. **Salt-Okunur ve Yetkili Oturum:** Sorgu, yalnızca talebi yapan kullanıcının RBAC/ABAC yetkileriyle (Row-Level Security) yürütülür.

---

## 4. Sentetik Veri Üretimi ve Model Eğitimi için Veri Kürasyonu

Yüksek kaliteli insan verisi sınırına yaklaştıkça, veri mühendisleri yeni nesil LLM ve ajan eğitim setlerinin küratörlerine dönüşmektedir:
- **Sentetik Veri Hattı:** Öğretmen (Teacher) modeller veya simülatörler aracılığıyla zorlu uç senaryoların (edge cases) üretilmesi ve deterministik doğrulayıcılarla (kod derleyici, birim test, matematiksel ispatlayıcı) filtrelenmesi (**Rejection Sampling**).
- **Veri Karışımı ve Kalite Puanlama:** Eğitim kümesinde kod, akıl yürütme, Türkçe teknik literatür ve alan bilgisinin dengelenmesi; düşük kaliteli/tekrarlı örneklerin otomatik elenmesi.
- **Veri Versiyonlama:** Eğitim setlerinin tıpkı kod gibi versiyonlanması (Iceberg snapshot / DVC / LakeFS) ile tam tekrarlanabilirlik (Reproducibility).

---

## ✅ Kendini Sına

1. Bir Text-to-SQL sisteminde LLM'in `DROP TABLE` veya tüm 50 TB'lık tabloyu tarayan bir sorgu çalıştırmasını engelleyen hangi deterministik katmanları kurarsınız?
2. Self-Healing bir pipeline'da neden "Semantic Layer" ve "Iceberg Branching (WAP)" birlikte kullanıldığında risk dramatik biçimde azalır?
3. Sentetik veri üretiminde "Model Collapse" (modelin kendi hatalı çıktılarıyla bozulması) riskini azaltmak için veri mühendisliği düzeyinde hangi doğrulama mekanizmaları şarttır?
