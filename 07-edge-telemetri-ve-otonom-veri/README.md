# Modül 7: Edge-to-Cloud Telemetri ve Otonom Sistem Verisi

> *"Saniyede binlerce karar veren otonom bir sistem için 500 milisaniye gecikmiş veri, hiç var olmamış veriyle eşdeğerdir."* — **Gerçek Zamanlı Sistemler İlkesi**

Otonom araçlar, insansız hava araçları (İHA/SİHA), endüstriyel robotlar, savunma sistemleri ve uydu/IoT ağları; geleneksel web trafiğinden çok farklı olarak **yüksek frekanslı, zaman-duyarlı ve kesintili ağlara maruz** telemetri verisi üretir.

---

## 1. Yüksek Frekanslı Sensör ve Telemetri Verisinin Anatomisi

| Veri Kaynağı | Tipik Frekans / Bant Genişliği | Veri Tipi |
| :--- | :--- | :--- |
| **IMU / GPS / Batarya / Motor Telemetrisi** | 50 Hz - 1000 Hz (KB/s) | Yapısal zaman serisi |
| **CAN-Bus / MAVLink Paketleri** | 100 Hz - 2000 Hz | İkili (Binary) protokol |
| **LiDAR / Radar Nokta Bulutu** | 10 - 30 Hz (50 - 300 MB/s) | Yoğun 3D tensör / ikili akış |
| **EO/IR Kamera & RF Spektrum** | 30 - 120 FPS (100+ MB/s - GB/s) | Görüntü / I-Q ham sinyal |

---

## 2. Edge-to-Cloud Mimarisi ve Store-and-Forward

Saha cihazları (İHA, gemi, maden kamyonu, uzak baz istasyonu) her zaman yüksek hızlı internete sahip değildir. Bağlantı koptuğunda veri kaybolmamalıdır.

```mermaid
flowchart LR
    SENS["Sensörler\n(IMU, GPS, LiDAR, RF)"] --> RING["Edge Ring Buffer\n(RAM / NVMe)"]
    RING --> FILT["Edge Filtreleme &\nAnomali Tespiti\n(Deadband / Downsample)"]
    FILT --> COMP["Sıkıştırma\n(Protobuf + Zstd / Gorilla)"]
    COMP --> SF["Store-and-Forward\nYerel Kuyruk (SQLite / Disk WAL)"]
    SF -->|Bağlantı Gelince Batch Sync| CLOUD["Bulut / Yer İstasyonu\n(Kafka / ClickHouse / Iceberg)"]
```

**Sınır Bilişim (Edge) Mühendislik İlkeleri:**
1. **Deadband & Downsampling:** Sabit duran bir sensörden saniyede 1000 kez aynı `24.0°C` değerini merkeze göndermek yerine, yalnızca anlamlı değişimde veya özet (min/max/avg) periyotlarında veri iletilir.
2. **Öncelikli Kuyruklama (Priority Queuing):** Kritik arıza/alarm paketleri düşük bant genişliğinde bile anında gider; yüksek hacimli ham video/LiDAR kayıtları üsse dönünce (Wi-Fi/Fiber) senkronize edilir.
3. **Zaman Senkronizasyonu:** Farklı sensörlerin verisini birleştirebilmek (Sensor Fusion) için cihaz saatleri **PTP (Precision Time Protocol)** veya **GPS PPS** ile mikrosaniye düzeyinde senkronize edilir.

---

## 3. Zaman Serisi Veritabanları (Time-Series DB)

Geleneksel B-Tree tabanlı OLTP veritabanları saniyede 500.000+ zaman serisi yazımında tıkanır. Zaman serisi motorları özel sıkıştırma ve depolama yapıları kullanır:

| Motor | Mimari Temel | Güçlü Yönü |
| :--- | :--- | :--- |
| **ClickHouse** | Sütun bazlı MergeTree ailesi | Saniyede milyonlarca satır ingest, milisaniyelik analitik agregasyon, Gorilla/DoubleDelta/ZSTD kodekleri |
| **TimescaleDB** | PostgreSQL üzerinde Hypertable (otomatik zaman bölümleme) | Tam SQL/PostGIS uyumluluğu, mevcut Postgres ekosistemi |
| **QuestDB** | Bellek-eşlemeli (mmap) sütun bazlı, sıfır GC | Ultra düşük gecikmeli finansal ve sensör tick verisi |

### Zaman Serisi Sıkıştırma Kodekleri
- **Delta / DoubleDelta (Delta-of-Delta):** Zaman damgaları düzenli aralıklarla (`100ms, 200ms, 300ms`) arttığı için farkın farkı çoğu zaman `0` olur; 8 byte'lık timestamp birkaç bite iner.
- **Gorilla (XOR Compression):** Sürekli değişen kayan noktalı (float64) sensör okumalarında ardışık değerlerin XOR farkı sıkıştırılır.

---

## 4. Gerçek Zamanlı Anomali Tespiti

Telemetri akışında anomaliler iki katmanda yakalanır:
- **Katman 1 (Milisaniye - Edge/Stream):** Kural tabanlı eşikler, kayan pencere **Z-Score** veya **EWMA (Üstel Hareketli Ortalama)** ile ani voltaj düşüşü, aşırı titreşim veya irtifa sapması alarmı.
- **Katman 2 (Saniye/Dakika - Cloud):** Çok değişkenli ML modelleri (Isolation Forest, Autoencoder) ile bileşen arızasını gerçekleşmeden önce öngörme (**Predictive Maintenance**).

> 🛠️ **Uygulama:** ClickHouse + Grafana + yüksek frekanslı telemetri üreticisi ile gerçek zamanlı anomali tespiti için [Lab 05: High-Frequency Telemetry Ingest](../labs/05-high-frequency-telemetry-ingest/README.md) projesine göz atın.

---

## ✅ Kendini Sına

1. Bağlantısı sık kopan bir saha aracında `Store-and-Forward` kuyruğu dolduğunda (disk %100 olduğunda) hangi politikayı uygularsınız (Ring Buffer / Eski düşük öncelikli veriyi düşürme)?
2. ClickHouse'da `DoubleDelta` ve `Gorilla` kodekleri neden genel amaçlı gzip'e kıyasla zaman serisi verisinde çok daha yüksek sıkıştırma ve hız sağlar?
3. Sensör füzyonunda cihaz saatlerinin 200 ms kayık olması otonom karar mekanizmasını nasıl etkiler?
