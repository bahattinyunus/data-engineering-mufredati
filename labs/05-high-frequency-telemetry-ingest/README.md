# Lab 05: High-Frequency Telemetry Ingest & Gerçek Zamanlı Anomali Tespiti

Bu laboratuvarda, otonom araç / İHA / endüstriyel sensörlerden gelen yüksek frekanslı telemetri verilerini **ClickHouse** zaman serisi sıkıştırma kodekleri (`DoubleDelta`, `Gorilla`, `ZSTD`) ile depoluyor ve kayan pencere **Z-Score** ile gerçek zamanlı anomali tespiti yapıyoruz.

## Mimari

```mermaid
flowchart LR
    GEN["Telemetri Üretici\n(Batch HTTP Ingest + Z-Score)"] --> CH["ClickHouse\nMergeTree (DoubleDelta + Gorilla)"]
    CH --> MV["Materialized View\n1-Saniyelik Özet (Rollup)"]
    MV --> GRAF["Grafana Dashboard"]
```

## Kurulum ve Çalıştırma

1. ClickHouse ve Grafana'yı başlatın:
   ```bash
   cd labs/05-high-frequency-telemetry-ingest
   docker compose up -d
   ```

2. Şemayı yükleyin:
   ```bash
   docker exec -i telemetry-clickhouse clickhouse-client --multiquery < schema.sql
   ```

3. Yüksek frekanslı telemetri üreticisini çalıştırın:
   ```bash
   pip install -r requirements.txt
   python telemetry_generator.py
   ```
   - Grafana: `http://localhost:3000` (`admin` / `admin`)
