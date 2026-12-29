> *“İnsan bu dünyaya ilim ve dua vasıtasıyla tekemmül etmek için gelmiştir.”*  
> — **Bediüzzaman Said Nursî**

﻿# 🛢️ Data Engineering Müfredatı: Ham Veriden Otonom Zekaya

> *"Veri yeni petroldür; ancak ham petrol rafine edilmeden bir motoru çalıştıramayacağı gibi, işlenmemiş veri de tek başına bir zeka üretemez. Veri mühendisi, dijital çağın rafineri mimarıdır."* — **Clive Humby (2006) & Sistem Mimarisi Yorumu**

> *"Tanrı'ya güveniriz; diğer herkes veri getirmelidir."* — **W. Edwards Deming**

![Durum](https://img.shields.io/badge/Durum-Aktif_Geliştirme-brightgreen)
![Odak](https://img.shields.io/badge/Odak-First--Principles_%26_Post--AI_Data-blue)
![Modüller](https://img.shields.io/badge/Modüller-8_Ana_Modül-orange)
![Laboratuvarlar](https://img.shields.io/badge/Laboratuvarlar-5_Uygulamalı_Lab-purple)
![Dil](https://img.shields.io/badge/Dil-Türkçe-red)
![Lisans](https://img.shields.io/badge/Lisans-MIT-lightgrey)

---

## 📑 İçindekiler

- [📖 Manifesto: Neden Bu Külliyat Var?](#-manifesto-neden-bu-külliyat-var)
- [🏛️ Tarihsel Evrim ve Kurucu Zihinler](#️-tarihsel-evrim-ve-kurucu-zihinler)
- [⚖️ Veri Mühendisliğinin 7 Altın Kuralı](#️-veri-mühendisliğinin-7-altın-kuralı)
- [🏗️ Uçtan Uca Modern Post-AI Veri Mimarisi](#️-uçtan-uca-modern-post-ai-veri-mimarisi)
- [🗺️ Müfredat Yol Haritası (8 Modül)](#️-müfredat-yol-haritası)
- [🛠️ Uygulamalı Mühendislik Laboratuvarları (5 Lab)](#️-uygulamalı-mühendislik-laboratuvarları-labs)
- [🚀 Hızlı Başlangıç](#-hızlı-başlangıç)
- [📚 Başucu Kaynakları ve Okuma Listesi](#-başucu-kaynakları-ve-okuma-listesi)
- [🤝 Katkıda Bulunma](#-katkıda-bulunma)

---

## 📖 Manifesto: Neden Bu Külliyat Var?

Modern teknoloji dünyasında herkes devasa dil modelleri (LLM) eğitmek, otonom ajanlar kurgulamak veya gerçek zamanlı karar mekanizmaları inşa etmek istiyor. Ancak sahadaki acı gerçek şudur: **Yapay zeka projelerinin büyük çoğunluğu algoritma yetersizliğinden değil, veri altyapısının çökmesinden dolayı başarısız olur.**

> *"Daha fazla veri, her zaman daha zeki algoritmaları yener."* — **Peter Norvig (Google Araştırma Direktörü)**

> *"Kötü tasarlanmış bir sistemde veri toplamak, kanalizasyon borusuna altın dökmeye benzer; çıkışta elinizde yine sadece atık kalır."* — **Veri Mimarisi Aksiyomu**

Bu depo, sadece "hangi bulut aracına nasıl tıklanır" veya "hangi kütüphane nasıl import edilir" rehberi değildir. Bu müfredat; **verinin diskteki manyetik/elektronik izinden başlayıp, kıtalararası dağıtık sistemlerde akmasına, oradan da yapay zeka ajanlarının sinir ağlarını beslemesine kadar uzanan tüm yaşam döngüsünü** temel prensiplerden (First-Principles) itibaren öğreten açık kaynaklı bir mühendislik külliyatıdır.

---

## 🏛️ Tarihsel Evrim ve Kurucu Zihinler

Bir mimariyi geleceğe hazırlamak için geçmişteki darboğazları ve o darboğazları aşan büyük zihinlerin sözlerini anlamak gerekir:

> *"Gelecekteki kullanıcılar ve uygulama programları, verinin makinede fiziksel olarak nasıl temsil edildiğinden ve nasıl erişildiğinden bağımsız olmalıdır."* — **Edgar F. Codd (1970, İlişkisel Modelin Kurucusu)**

| Dönem | Mimari Paradigma | Kurucu Vizyon ve Çözülen Darboğaz |
| :--- | :--- | :--- |
| **1970 - 1990** | **İlişkisel Veritabanları (RDBMS) & Mainframe** | Verinin tutarlı (ACID) saklanması gerekiyordu. **Edgar F. Codd** ilişkisel cebiri, **Jim Gray** ise transaction (işlem) güvenliğini sistemleştirdi. |
| **1990 - 2005** | **Kurumsal Veri Ambarları (EDW) & ETL** | Operasyonel yük ile analitik yük ayrıldı. **Ralph Kimball** ve **Bill Inmon** metodolojileri ile karar destek sistemleri doğdu. |
| **2006 - 2015** | **Büyük Veri (Big Data) & Hadoop Ekosistemi** | İnternet ölçeğinde yapısal olmayan veri patladı. Tek makine yetmeyince Google (GFS/MapReduce) dağıtık hesaplama çağını başlattı. |
| **2015 - 2023** | **Bulut Veri Ambarları, Streaming & ELT** | Depolama ile hesaplama ayrıştı. Apache Kafka ve Flink ile saniyeler içinde akan veri (Streaming) norm haline geldi. |
| **2024 ve Sonrası** | **Open Lakehouse & Post-AI Veri Mimarileri** | Kapalı formatlar yerini Apache Iceberg gibi açık standartlara bıraktı. Veri boru hatları artık sadece insanlara grafik çizmek için değil, **LLM'leri (RAG), otonom ajanları ve Edge-AI sistemlerini** gerçek zamanlı beslemek için inşa ediliyor. |

> *"Veri tabanı sistemlerinde bir işlem (transaction) ya tamamen gerçekleşir ya da hiç gerçekleşmemiş sayılır; ara durum, kaosun başlangıcıdır."* — **Jim Gray (Turing Ödüllü Veritabanı Mimarı)**

---

## ⚖️ Veri Mühendisliğinin 7 Altın Kuralı

Bu müfredat boyunca yazacağınız her satır kodda ve çizeceğiniz her mimari diyagramda şu 7 temel yasa geçerlidir:

1. **Araçlar Geçicidir, Fizik Kalıcıdır:** Spark, Flink veya Airflow yarın yerini başka motorlara bırakabilir. Ancak **Disk I/O, Ağ Bant Genişliği, Bellek Hiyerarşisi ve Serileştirme Maliyeti** evrenin değişmez fizik kurallarıdır.
   > *"Bir nanosaniye nedir? Işığın boşlukta yaklaşık 30 santimetre yol aldığı süredir. Dağıtık sistem tasarlarken ışığın hızıyla savaştığınızı asla unutmayın."* — **Grace Hopper**
2. **Idempotency (Eşgüçlülük) Tartışılamaz:** Bir veri boru hattı (pipeline) hata verip 10 kez tekrar çalıştırılsa bile, hedef sistemdeki sonuç 1 kez çalışmış gibi deterministik ve temiz kalmalıdır.
3. **Şema Bir Sözleşmedir (Data Contracts):** Üretici (Producer) sistemin habersizce değiştirdiği bir kolon tipi, tüketici (Consumer) sistemde gece yarısı alarmlarına dönüşmemelidir. Şema doğrulaması verinin kaynağında yapılır.
4. **Veri Yerçekimi (Data Gravity):** Terabaytlarca veriyi işlemin yanına taşımak yerine, kodu ve işlemi verinin bulunduğu yere götürmek hem maliyeti hem de gecikmeyi (latency) dramatik biçimde düşürür.
5. **Değişmezlik (Immutability):** Ham veriyi (Raw Layer) asla yerinde güncellemeyin veya silmeyin. Hatalı bir dönüşüm kodunu düzeltip geçmişi yeniden hesaplayabilmenin (Time Travel / Backfill) tek yolu değişmez ham veri kayıtlarıdır.
   > *"İnsanlar hata yapar, kodlar hata yapar; fakat değişmez (append-only) bir olay günlüğü (log), gerçeğin tek ve sarsılmaz kaynağıdır."* — **Jay Kreps (Apache Kafka Eş-Yaratıcısı)**
6. **Gözlemlenebilirlik Olmadan Üretim Olmaz:** "Pipeline yeşil yanıyor ama tablo boş" sendromunu önlemek için satır sayısı, veri tazeliği (freshness), dağılım kayması (data drift) ve köken takibi (data lineage) zorunludur.
7. **Maliyet Bir Mimari Metriğidir:** Kötü yazılmış bir `JOIN` veya bölümlenmemiş (unpartitioned) bir sorgu, bulut faturanızı bir gecede katlayabilir. FinOps, veri mühendisliğinin ayrılmaz parçasıdır.

---

## 🏗️ Uçtan Uca Modern Post-AI Veri Mimarisi

```mermaid
flowchart LR
    subgraph Sources["1. Kaynaklar"]
        OLTP["OLTP DB\n(PostgreSQL)"]
        EDGE["Edge / İHA / IoT\n(Sensör & Telemetri)"]
        UNST["Doküman / PDF / Kod\n(Yapısal Olmayan)"]
    end

    subgraph Ingest["2. Alım & Akış"]
        CDC["Debezium CDC\n(WAL)"]
        KAFKA["Apache Kafka\n(Commit Log)"]
        FLINK["Apache Flink\n(Stateful Stream)"]
    end

    subgraph Storage["3. Open Lakehouse & Özel Depolar"]
        ICE["Apache Iceberg\n(Bronze → Silver → Gold)"]
        TSDB["ClickHouse\n(Time-Series)"]
        VDB["Qdrant / pgvector\n(Vector DB)"]
    end

    subgraph Serve["4. Tüketim & Otonom Zeka"]
        BI["BI & Analitik\n(DuckDB / dbt)"]
        AI["RAG & Feature Store\n(LLM / ML)"]
        AGENT["Otonom Veri Ajanları\n(Self-Healing / Text-to-SQL)"]
    end

    OLTP --> CDC --> KAFKA
    EDGE --> KAFKA
    UNST --> KAFKA
    KAFKA --> FLINK
    FLINK --> ICE
    FLINK --> TSDB
    FLINK --> VDB
    ICE --> BI
    ICE --> AI
    VDB --> AI
    TSDB --> BI
    BI --> AGENT
    AI --> AGENT
```

---

## 🗺️ Müfredat Yol Haritası

Müfredat, sıfırdan uzmanlığa doğru ilerleyen **8 ana modül** ve **5 uygulamalı mühendislik laboratuvarından** oluşmaktadır:

| Modül | Başlık | Seviye | Dizin |
| :--- | :--- | :--- | :--- |
| **Modül 1** | Veri Sistemlerinin Temelleri ve Depolama Fiziği | Temel - Orta | [01-veri-sistemlerinin-temelleri](./01-veri-sistemlerinin-temelleri/README.md) |
| **Modül 2** | Veri Modelleme ve Depolama Mimarileri | Orta | [02-veri-modelleme-ve-depolama](./02-veri-modelleme-ve-depolama/README.md) |
| **Modül 3** | Dağıtık İşlem Motorları ve Akış (Streaming) Mimarileri | Orta - İleri | [03-dagitik-islem-ve-akis-mimarileri](./03-dagitik-islem-ve-akis-mimarileri/README.md) |
| **Modül 4** | Veri Boru Hatları, CDC ve Orkestrasyon | Orta - İleri | [04-veri-boru-hatlari-ve-orkestrasyon](./04-veri-boru-hatlari-ve-orkestrasyon/README.md) |
| **Modül 5** | Veri Kalitesi, Gözlemlenebilirlik ve Yönetişim | İleri | [05-veri-kalitesi-gozlemlenebilirlik-ve-guvenlik](./05-veri-kalitesi-gozlemlenebilirlik-ve-guvenlik/README.md) |
| **Modül 6** | Post-AI Veri Mühendisliği ve Vektör Sistemleri | İleri | [06-ai-ve-vektor-veri-sistemleri](./06-ai-ve-vektor-veri-sistemleri/README.md) |
| **Modül 7** | Edge-to-Cloud Telemetri ve Otonom Sistem Verisi | Uzman | [07-edge-telemetri-ve-otonom-veri](./07-edge-telemetri-ve-otonom-veri/README.md) |
| **Modül 8** | Otonom Veri Mühendisliği (Agentic Data Engineering) | Uzman | [08-otonom-veri-muhendisligi](./08-otonom-veri-muhendisligi/README.md) |

---

### [Modül 1: Veri Sistemlerinin Temelleri ve Depolama Fiziği](./01-veri-sistemlerinin-temelleri/README.md)
> *"Veri yapılarını ve bellek düzenini anlamadan yazılan her dağıtık sistem, kum üzerine inşa edilmiş bir gökdelendir."* — **Martin Kleppmann**

* Verinin disk ve bellekteki temsili (Row-oriented vs Column-oriented) ve donanım gecikme hiyerarşisi.
* Depolama motorları: **B-Tree** (OLTP okuma optimizasyonu) vs **LSM-Tree** (Log-Structured Merge-Tree, yüksek yazma hızı).
* Modern dosya formatları ve sıkıştırma algoritmaları: **Apache Parquet, ORC, Avro, Arrow** (Zero-copy bellek paylaşımı).
* Dağıtık sistem temelleri: CAP Teoremi, PACELC, Konsensüs algoritmaları (Raft, Paxos), Replikasyon ve Partitioning (Sharding).

---

### [Modül 2: Veri Modelleme ve Depolama Mimarileri](./02-veri-modelleme-ve-depolama/README.md)
> *"Veri ambarı sadece bir teknoloji yığını değil, bir kurumun geçmişini ve bugününü tutarlı biçimde sorgulayabilme disiplinidir."* — **Ralph Kimball**

* OLTP (İşlemsel) ve OLAP (Analitik) iş yüklerinin anatomisi.
* Boyutsal Modelleme (Dimensional Modeling): **Kimball** (Star/Snowflake Schema, Fact & Dimension tabloları, SCD Type 1-2-3) ve **Inmon** yaklaşımları.
* Data Vault 2.0: Kurumsal ölçekte denetlenebilir ve esnek modelleme.
* **Data Lakehouse Devrimi:** Açık tablo formatlarının iç mimarisi (**Apache Iceberg**, Delta Lake, Apache Hudi), ACID işlemler, Schema Evolution ve Time Travel.

---

### [Modül 3: Dağıtık İşlem Motorları ve Akış (Streaming) Mimarileri](./03-dagitik-islem-ve-akis-mimarileri/README.md)
> *"Dağıtık sistem; varlığından bile haberdar olmadığınız bir bilgisayarın çökmesinin, kendi bilgisayarınızı kullanılamaz hale getirdiği sistemdir."* — **Leslie Lamport**

* Batch (Yığın) vs Micro-Batch vs True Streaming paradigmaları.
* **Apache Spark İç Mimarisi:** DAG Scheduler, Catalyst Optimizer, Tungsten bellek yönetimi, Shuffle mekanizması ve veri eğriliği (Data Skew) çözümü.
* **Gerçek Zamanlı Akış:** **Apache Kafka** (Log mimarisi, Partition, Offset, ISR, KRaft, Exactly-Once Semantics) ve **Apache Flink** (Event Time vs Processing Time, Watermarks, Stateful Stream Processing).
* Modern Tek Düğüm (Single-Node) Devrimi: **DuckDB** ve **Polars** ile terabayt altı verilerde dağıtık sistem maliyetinden kurtulma.

---

### [Modül 4: Veri Boru Hatları, CDC ve Orkestrasyon](./04-veri-boru-hatlari-ve-orkestrasyon/README.md)
> *"Ham veri ile karar mekanizması arasındaki köprü olan veri boru hatları, yazılım mühendisliğinin titizliği ile inşa edilmelidir."* — **Joe Reis**

* ETL'den ELT'ye geçiş, Medallion Mimarisi (Bronze/Silver/Gold) ve modern dönüşüm katmanı (**dbt**, modüler SQL, testler ve dokümantasyon).
* **Change Data Capture (CDC):** Veritabanı işlem günlüklerinden (WAL - Write-Ahead Log) sıfır yükle gerçek zamanlı veri yakalama (**Debezium**).
* Modern Orkestrasyon: **Apache Airflow**, **Dagster** (Software-Defined Assets) ve **Prefect** karşılaştırması.
* Hata toleransı: Dead Letter Queues (DLQ), Exponential Backoff ve Backfilling stratejileri.

---

### [Modül 5: Veri Kalitesi, Gözlemlenebilirlik ve Yönetişim (Governance)](./05-veri-kalitesi-gozlemlenebilirlik-ve-guvenlik/README.md)
> *"Ölçemediğiniz şeyi yönetemezsiniz; kaynağını bilmediğiniz veriye ise asla güvenemezsiniz."* — **Veri Yönetişimi İlkesi**

* Veri Sözleşmeleri (Data Contracts) ve Şema Kayıt Defteri (Schema Registry).
* Otomatik veri testi, Write-Audit-Publish (WAP) deseni ve profilleme: Great Expectations, Soda, dbt tests.
* **Data Lineage (Veri Soykütüğü):** Bir kolonun kaynağından BI ekranına veya AI modeline kadar olan yolculuğunun haritalanması (OpenLineage).
* Güvenlik ve Regülasyon: PII (Kişisel Veri) maskeleme, Crypto-Shredding, satır/kolon bazlı erişim kontrolü (RBAC/ABAC) ve KVKK/GDPR uyumluluğu.

---

### [Modül 6: Post-AI Veri Mühendisliği ve Vektör Sistemleri](./06-ai-ve-vektor-veri-sistemleri/README.md)
> *"Yapay zeka çağında modeller metalaşıyor (commoditize); rekabet avantajını belirleyen tek şey, o modelleri besleyen tescilli ve temiz veri akışlarıdır."* — **Andrew Ng**

* Yapısal olmayan verilerin (PDF, ses, görüntü, kod, telemetri) büyük ölçekte ayrıştırılması ve MinHash/LSH ile tekilleştirilmesi.
* **RAG (Retrieval-Augmented Generation) Veri Boru Hatları:** Chunking stratejileri, metadata & ACL zenginleştirme ve sürekli senkronize edilen bilgi tabanları.
* **Vektör Veritabanları ve İndeksleme:** HNSW, IVF, Product Quantization algoritmalarının çalışma mantığı (Qdrant, Milvus, pgvector).
* **Feature Store (Özellik Deposu):** Eğitim (Offline) ve çıkarım (Online) aşamaları arasındaki veri tutarsızlığını (Training-Serving Skew) önleme (Feast).

---

### [Modül 7: Edge-to-Cloud Telemetri ve Otonom Sistem Verisi](./07-edge-telemetri-ve-otonom-veri/README.md)
> *"Saniyede binlerce karar veren otonom bir sistem için 500 milisaniye gecikmiş veri, hiç var olmamış veriyle eşdeğerdir."* — **Gerçek Zamanlı Sistemler İlkesi**

* Otonom araçlar, İHA'lar, savunma sistemleri ve IoT cihazlarından gelen yüksek frekanslı sensör verilerinin (LiDAR, RF, IMU, telemetri) yönetimi.
* Sınır bilişimde (Edge) veri filtreleme, sıkıştırma ve kesintili ağlarda (Store-and-Forward) veri senkronizasyonu.
* Zaman serisi veritabanları (Time-Series DB: TimescaleDB, ClickHouse, QuestDB) ve Gorilla/DoubleDelta sıkıştırma mimarisi.

---

### [Modül 8: Otonom Veri Mühendisliği (Agentic Data Engineering)](./08-otonom-veri-muhendisligi/README.md)
> *"Geleceğin veri platformları sadece veriyi taşımayacak; kendi şemasını onaran, sorgularını optimize eden ve anomalileri otonom çözen yaşayan organizmalara dönüşecek."*

* Kendi kendini onaran veri boru hatları (Self-Healing Pipelines): Hata loglarını okuyup izole sandbox'ta şema uyuşmazlıklarını düzelten AI ajanları.
* Doğal dilden güvenli ve deterministik SQL/Spark kodu üreten ajan mimarileri (Semantic Layer + SQLGlot AST Guardrails).
* Sentetik veri üretimi ve model eğitimi için veri kürasyonu.

---

## 🛠️ Uygulamalı Mühendislik Laboratuvarları (`labs/`)

> *"Duyarım ve unuturum. Görürüm ve hatırlarım. Yaparım ve anlarım."* — **Konfüçyüs**

Teoriyi pratiğe dökmek için her biri üretime yakın (production-grade) senaryolar, çalıştırılabilir kodlar ve `docker-compose` altyapıları içeren laboratuvar projeleri:

| Lab | Proje Adı | Odak ve Kazanım | Teknoloji Yığını |
| :--- | :--- | :--- | :--- |
| **Lab 01** | [`01-mini-lsm-storage-engine`](./labs/01-mini-lsm-storage-engine/README.md) | Sıfırdan MemTable, WAL, Bloom Filter, Sparse Index, SSTable ve Compaction içeren çalışan bir Key-Value depolama motoru. | Python (Sıfır Bağımlılık) |
| **Lab 02** | [`02-zero-downtime-cdc-pipeline`](./labs/02-zero-downtime-cdc-pipeline/README.md) | PostgreSQL üzerindeki canlı işlemlerin Debezium ve Kafka üzerinden kayıpsız yakalanıp eşgüçlü tüketici + DLQ ile işlenmesi. | PostgreSQL, Debezium, Kafka, Docker |
| **Lab 03** | [`03-open-lakehouse-iceberg`](./labs/03-open-lakehouse-iceberg/README.md) | MinIO üzerinde Apache Iceberg REST Catalog ve DuckDB ile ACID Lakehouse, Schema Evolution ve Time Travel. | MinIO, Apache Iceberg, PyIceberg, DuckDB |
| **Lab 04** | [`04-realtime-ai-rag-pipeline`](./labs/04-realtime-ai-rag-pipeline/README.md) | Dokümanları parçalayıp deterministik hash + ACL metadata ile Qdrant vektör veritabanına eşgüçlü yazan RAG veri hattı. | Python, Qdrant, Docker |
| **Lab 05** | [`05-high-frequency-telemetry-ingest`](./labs/05-high-frequency-telemetry-ingest/README.md) | Yüksek frekanslı İHA/sensör telemetrisini ClickHouse kodekleriyle toplayıp Z-Score ile gerçek zamanlı anomali tespiti. | ClickHouse, Grafana, Python, Docker |

---

## 🚀 Hızlı Başlangıç

Depoyu klonlayın ve sıfır bağımlılıklı ilk laboratuvarı (LSM-Tree depolama motoru) saniyeler içinde test edin:

```bash
git clone https://github.com/bahattinyunus/data-engineering-mufredati.git
cd data-engineering-mufredati

# Lab 01: Mini LSM-Tree depolama motoru birim testlerini çalıştırın
cd labs/01-mini-lsm-storage-engine
python -m unittest test_lsm_engine.py -v
```

Diğer laboratuvarlar (`Lab 02` - `Lab 05`) için **Docker & Docker Compose** kurulu olması yeterlidir. Her laboratuvarın kendi dizinindeki `README.md` dosyasında adım adım kurulum talimatları yer alır.

---

## 📚 Başucu Kaynakları ve Okuma Listesi

Bu müfredatın felsefesini besleyen temel eserler:
1. **Designing Data-Intensive Applications** — *Martin Kleppmann* (Veri sistemlerinin kutsal kitabı)
2. **Fundamentals of Data Engineering** — *Joe Reis & Matt Housley* (Yaşam döngüsü ve mimari bakış)
3. **The Data Warehouse Toolkit** — *Ralph Kimball* (Boyutsal modellemenin temelleri)
4. **Database Internals** — *Alex Petrov* (Depolama motorları ve dağıtık veritabanı iç yapısı)
5. **Streaming Systems** — *Tyler Akidau* (Zaman ve akış işleme matematiği)
6. **I Heart Logs: Event Data, Stream Processing, and Data Integration** — *Jay Kreps* (Log merkezli mimarinin felsefesi)

---

## 🤝 Katkıda Bulunma

Bu depo, Türkçe teknik literatüre derinlikli bir mühendislik kaynağı kazandırmak amacıyla oluşturulmuştur. Hata düzeltmeleri, yeni mimari diyagramlar veya laboratuvar senaryoları için [Katkıda Bulunma Rehberi](./CONTRIBUTING.md) üzerinden Pull Request gönderebilirsiniz.

> *"Veriyi kontrol eden geleceği yönetir; ancak verinin mimarisini kuran, geleceği inşa eder."*

---

<p align="center">
  <em>“İnsan bu dünyaya ilim ve dua vasıtasıyla tekemmül etmek için gelmiştir.”</em><br>
  <sub>— Bediüzzaman Said Nursî</sub>
</p>
