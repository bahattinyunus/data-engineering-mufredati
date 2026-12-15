# Modül 1: Veri Sistemlerinin Temelleri ve Depolama Fiziği

> *"Veri yapılarını ve bellek düzenini anlamadan yazılan her dağıtık sistem, kum üzerine inşa edilmiş bir gökdelendir."* — **Martin Kleppmann**

Bu modül, modern veri sistemlerinin altında yatan **donanım fiziğini, depolama motorlarını, dosya formatlarını ve dağıtık sistem teorisini** temel prensiplerden (First-Principles) itibaren inceler.

---

## 1. Donanım Fiziği ve Gecikme Hiyerarşisi

Bir veri mühendisi olarak tasarladığınız her sorgu ve pipeline, nihayetinde CPU önbelleği, RAM, SSD ve ağ kartları arasındaki fiziksel sınırlara tabidir.

| İşlem | Yaklaşık Gecikme | İnsan Ölçeği Analojisi (1 ns = 1 saniye) |
| :--- | :--- | :--- |
| L1 Cache Referansı | ~1 ns | 1 saniye |
| L2 Cache Referansı | ~4 ns | 4 saniye |
| Ana Bellek (RAM) Erişimi | ~100 ns | 1.5 dakika |
| NVMe SSD Rastgele Okuma (4 KB) | ~50 - 100 µs | 14 - 28 saat |
| Veri Merkezi İçi Ağ Gidiş-Dönüş | ~500 µs | ~6 gün |
| HDD Disk Seek (Mekanik Kafa) | ~5 - 10 ms | ~2 - 4 ay |
| Kıtalararası Ağ Paketi (İstanbul - ABD) | ~150 ms | ~4.7 yıl |

**Mühendislik Çıkarımı:**
- **Sıralı I/O (Sequential I/O)**, rastgele I/O'dan (Random I/O) katbekat hızlıdır (SSD'lerde bile prefetching ve blok hizalaması nedeniyle).
- Ağ üzerinden gereksiz veri taşımamak (**Predicate Pushdown**, **Column Pruning**) en büyük performans kazancıdır.

---

## 2. Satır Bazlı (Row-Oriented) vs Sütun Bazlı (Column-Oriented) Depolama

### Satır Bazlı Depolama (OLTP)
Bir kaydın tüm kolonları diskte yan yana durur:
`[id:1, ad:"Ali", tutar:250] [id:2, ad:"Ayşe", tutar:400]`
- **Güçlü Yönü:** Tek bir kullanıcı kaydını okumak, eklemek (`INSERT`) veya güncellemek (`UPDATE`) tek bir disk sayfasında biter.
- **Zayıf Yönü:** 100 kolonlu bir tabloda sadece `SUM(tutar)` almak için tüm 100 kolonu diskten okumak gerekir.

### Sütun Bazlı Depolama (OLAP)
Aynı kolona ait değerler diskte yan yana durur:
- `id`: `[1, 2, ...]`
- `ad`: `["Ali", "Ayşe", ...]`
- `tutar`: `[250, 400, ...]`
- **Güçlü Yönü:**
  1. **Sütun Budama (Column Pruning):** Yalnızca sorgulanan kolonlar okunur.
  2. **Yüksek Sıkıştırma:** Aynı veri tipindeki benzer değerler yan yana olduğu için **Run-Length Encoding (RLE)**, **Dictionary Encoding** ve **Delta Encoding** ile 5x-20x sıkıştırma sağlanır.
  3. **Vektörel İşleme (SIMD):** CPU tek bir komutta birden fazla sütun değerini paralel işleyebilir.

---

## 3. Depolama Motorları: B-Tree vs LSM-Tree

```mermaid
flowchart LR
    subgraph BTree["B-Tree (PostgreSQL, MySQL InnoDB)"]
        W1[Yazma / Güncelleme] --> P1[Diskte Yerinde Güncelleme\n4KB-16KB Sayfalar]
        P1 --> WAL1[WAL - Crash Recovery]
    end

    subgraph LSM["LSM-Tree (RocksDB, Cassandra, ClickHouse)"]
        W2[Yazma] --> WAL2[Append-Only WAL]
        WAL2 --> MEM[MemTable - RAM'de Sıralı]
        MEM -->|Dolunca Flush| SST1[L0 SSTable - Değişmez]
        SST1 -->|Compaction| SST2[L1 / L2 SSTables]
    end
```

### B-Tree (Balanced Tree)
- Veriyi sabit boyutlu sayfalarda (genellikle 4 KB - 16 KB) sıralı tutar.
- **Okuma Hızı:** $O(\log_B N)$ — genellikle 3-4 disk okuması ile milyarlarca kayıt içinden tekil kayıt bulunur.
- **Yazma Maliyeti (Write Amplification):** Bir sayfa dolduğunda bölünür (page split) ve rastgele disk I/O oluşur.

### LSM-Tree (Log-Structured Merge-Tree)
- Rastgele yazmaları **sıralı (append-only)** yazmalara dönüştürür.
- **Bileşenler:**
  1. **WAL (Write-Ahead Log):** Güç kesintisinde veri kaybını önleyen sıralı günlük.
  2. **MemTable:** RAM üzerinde tutulan sıralı ağaç yapısı (Red-Black Tree / SkipList).
  3. **SSTable (Sorted String Table):** MemTable dolduğunda diske yazılan, **değişmez (immutable)** sıralı dosyalar.
  4. **Bloom Filter:** Bir anahtarın bir SSTable içinde *kesinlikle olmadığını* $O(1)$ sürede söyleyerek gereksiz disk okumalarını önleyen olasılıksal veri yapısı.
  5. **Compaction:** Eski/silinmiş (Tombstone) kayıtları temizleyip SSTable'ları birleştiren arka plan süreci.

> 🛠️ **Uygulama:** Kendi LSM-Tree motorunuzu yazmak için [Lab 01: Mini LSM Storage Engine](../labs/01-mini-lsm-storage-engine/README.md) projesine göz atın.

---

## 4. Modern Dosya Formatları ve Bellek İçi Temsil

| Format | Yapı | Ana Kullanım Alanı | Öne Çıkan Özellik |
| :--- | :--- | :--- | :--- |
| **Apache Parquet** | Sütun bazlı (Columnar) | Data Lake, Analitik (Spark, DuckDB, Iceberg) | Row Group + Page min/max istatistikleri ile veri atlama (Data Skipping) |
| **Apache ORC** | Sütun bazlı (Columnar) | Hive, Trino ekosistemleri | Güçlü ACID ve indeksleme desteği |
| **Apache Avro** | Satır bazlı (Row-based) | Kafka mesajları, CDC akışları | Şema gömülü/ayrı tutulabilir, şema evrimine (Schema Evolution) mükemmel uyum |
| **Apache Arrow** | Bellek içi sütun bazlı | Sistemler arası veri transferi (Zero-Copy) | Serileştirme/Deserileştirme (SerDe) maliyetini ortadan kaldırır |

---

## 5. Dağıtık Sistem Temelleri

### CAP ve PACELC Teoremleri
- **CAP:** Ağ bölünmesi (**P**artition) anında sistem ya Tutarlılığı (**C**onsistency) ya da Erişilebilirliği (**A**vailability) seçmek zorundadır.
- **PACELC (Daniel Abadi):** Ağ bölünmesi *yokken* (**E**lse) bile sistem Gecikme (**L**atency) ile Tutarlılık (**C**onsistency) arasında ödünleşim yapar.

### Replikasyon ve Bölümlendirme (Partitioning / Sharding)
- **Single-Leader Replikasyon:** Tüm yazmalar liderde, okumalar takipçilerde (replication lag riski).
- **Leaderless (Quorum):** $W + R > N$ kuralı ile yüksek erişilebilirlik (Cassandra, DynamoDB).
- **Consistent Hashing:** Düğüm eklendiğinde veya çöktüğünde yalnızca minimum miktarda anahtarın yeniden dağıtılmasını sağlar.
- **Konsensüs (Raft / Paxos):** Dağıtık düğümlerin lider seçimi ve log sıralaması üzerinde mutabık kalması (etcd, Kafka KRaft, CockroachDB).

---

## ✅ Kendini Sına

1. Neden `SELECT COUNT(*) FROM events WHERE country = 'TR'` sorgusu Parquet üzerinde CSV'ye kıyasla yüzlerce kat hızlı çalışır?
2. Bir LSM-Tree veritabanında `DELETE` işlemi neden diski anında boşaltmaz? Tombstone nedir?
3. Consistent Hashing kullanılmadan `hash(key) % N` ile sharding yapılırsa yeni bir sunucu eklendiğinde ne olur?
4. Apache Arrow, Spark ile Python (PySpark) arasındaki veri aktarımını neden dramatik biçimde hızlandırır?
