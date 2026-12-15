# Modül 3: Dağıtık İşlem Motorları ve Akış (Streaming) Mimarileri

> *"Dağıtık sistem; varlığından bile haberdar olmadığınız bir bilgisayarın çökmesinin, kendi bilgisayarınızı kullanılamaz hale getirdiği sistemdir."* — **Leslie Lamport**

Bu modül; terabaytlarca veriyi paralel işleyen dağıtık motorların (**Apache Spark**), sürekli akan olay sistemlerinin (**Apache Kafka**, **Apache Flink**) ve modern tek-düğüm devriminin (**DuckDB**, **Polars**) iç mimarisini inceler.

---

## 1. İşleme Paradigmaları: Batch vs Micro-Batch vs True Streaming

| Paradigma | Gecikme | Durum (State) Yönetimi | Tipik Motorlar |
| :--- | :--- | :--- | :--- |
| **Batch (Yığın)** | Dakika - Saat | Sınırlı (Bounded) veri | Spark, Trino, DuckDB |
| **Micro-Batch** | Saniye | Küçük zaman dilimlerinde yığın | Spark Structured Streaming |
| **True Streaming** | Milisaniye | Olay bazlı sürekli durum (Stateful) | Apache Flink, Kafka Streams |

---

## 2. Apache Spark İç Mimarisi

Spark bir sorguyu çalıştırdığında doğrudan kodunuzu satır satır yürütmez; çok katmanlı bir optimizasyon boru hattından geçirir:

```mermaid
flowchart LR
    SQL["DataFrame / SQL"] --> ULP["Unresolved\nLogical Plan"]
    ULP -->|Catalog| LP["Analyzed\nLogical Plan"]
    LP -->|Catalyst Optimizer| OLP["Optimized\nLogical Plan"]
    OLP --> PP["Physical Plans\n(Cost Model)"]
    PP -->|Tungsten Whole-Stage Codegen| RDD["Executor Tasks\n(JVM Bytecode)"]
```

- **Catalyst Optimizer:** Predicate Pushdown, Constant Folding ve Projection Pruning gibi mantıksal optimizasyonları uygular.
- **Tungsten:** Veriyi JVM nesneleri (yüksek GC maliyeti) yerine off-heap ikili bellek formatında tutar ve çalışma zamanında optimize edilmiş bytecode üretir.
- **Shuffle ve Veri Eğriliği (Data Skew):** `GROUP BY` veya `JOIN` sırasında aynı anahtarların aynı executor'a gitmesi gerekir. Eğer tek bir anahtar (örn. `user_id = NULL` veya bot hesabı) verinin %40'ını oluşturuyorsa tek bir görev saatlerce takılır (**Straggler Task**).
  - **Çözümler:** Adaptive Query Execution (**AQE**), **Broadcast Hash Join** (küçük tablo < 10-100 MB ise), ve **Salting** (anahtara rastgele ek ekleyerek dağıtma).

---

## 3. Gerçek Zamanlı Akış: Apache Kafka

Kafka yalnızca bir mesaj kuyruğu değil, **dağıtık, değiştirilemez (append-only) bir olay günlüğüdür (Distributed Commit Log)**.

- **Topic & Partition:** Her Topic paralel işleme için Partition'lara bölünür. Sıralama garantisi *yalnızca Partition içinde* geçerlidir.
- **Offset:** Tüketiciler (Consumer Group) mesajları silmez; her tüketici kendi okuduğu offset'i takip eder. Bu sayede aynı veri akışı hem analitik hem ML hem de bildirim servisleri tarafından bağımsız tüketilebilir.
- **ISR (In-Sync Replicas) & `acks=all`:** Veri kaybını önlemek için yazmanın yalnızca liderde değil, senkronize tüm replikalarda onaylanması sağlanır.
- **KRaft:** Modern Kafka mimarisinde ZooKeeper kaldırılmış, metaveri yönetimi Raft tabanlı KRaft protokolüne geçmiştir.

---

## 4. Apache Flink: Zaman ve Durum Matematiği

Gerçek zamanlı akışta ağ gecikmeleri nedeniyle olaylar her zaman oluştukları sırayla gelmez (**Out-of-Order Events**).

- **Event Time vs Processing Time:**
  - *Event Time:* Olayın cihazda/kaynakta gerçekleştiği gerçek zaman.
  - *Processing Time:* Olayın Flink sunucusuna ulaştığı zaman. Deterministik sonuçlar için daima **Event Time** esas alınmalıdır.
- **Watermark:** *"Bu zaman damgasından ($t$) daha eski bir olayın artık gelmeyeceğini varsayıyorum"* diyen ilerleyen bir zaman işaretçisidir. Pencere (Tumbling, Sliding, Session Window) hesaplamalarının ne zaman tetikleneceğini belirler.
- **Checkpointing (Chandy-Lamport):** Akışı durdurmadan tüm operatörlerin yerel durumunu (RocksDB State Backend) asenkron olarak S3/HDFS'e kaydeder; çökme anında **Exactly-Once** garantisiyle kaldığı yerden devam eder.

---

## 5. Tek Düğüm (Single-Node) Devrimi: DuckDB & Polars

> *"Büyük veri öldü; çoğu kurumun analitik verisi tek bir modern sunucunun RAM/NVMe kapasitesine sığıyor."*

- **DuckDB:** Gömülü (in-process) analitik OLAP veritabanıdır ("Analitik dünyanın SQLite'ı"). Vektörel yürütme motoru ile S3/MinIO üzerindeki Parquet ve Iceberg dosyalarını doğrudan sorgular.
- **Polars:** Rust ve Apache Arrow üzerine inşa edilmiş, çok çekirdekli, lazy evaluation (tembel değerlendirme) destekli DataFrame kütüphanesidir. Pandas'a kıyasla bellek kullanımı çok düşük ve katbekat hızlıdır.

**Altın Kural:** Veriniz < 500 GB ise hemen 20 düğümlük Spark kümesi kurmayın; önce DuckDB veya Polars ile tek düğümde çözmeyi değerlendirin (**FinOps**).

---

## ✅ Kendini Sına

1. Spark'ta `Broadcast Join` hangi koşullarda kullanılır ve neyi ortadan kaldırır?
2. Kafka'da bir Topic'in 4 Partition'ı varken aynı Consumer Group içinde 6 Consumer çalıştırırsanız ne olur?
3. Flink'te geç gelen bir veri (Late Event) Watermark'ı kaçırırsa hangi stratejiler uygulanabilir (`Allowed Lateness`, `Side Output`)?
4. Ne zaman DuckDB yerine Spark/Trino tercih edilmelidir?
