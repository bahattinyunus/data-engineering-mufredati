# Lab 02: Zero-Downtime CDC Pipeline (PostgreSQL -> Debezium -> Kafka)

Bu laboratuvarda, operasyonel bir PostgreSQL veritabanındaki `INSERT`, `UPDATE` ve `DELETE` işlemlerini veritabanına sorgu yükü bindirmeden **Write-Ahead Log (WAL)** üzerinden gerçek zamanlı yakalayıp Kafka'ya aktarıyoruz.

## Mimari Akış

```mermaid
flowchart LR
    PG["PostgreSQL\n(wal_level=logical)"] -->|Logical Replication| DBZ["Debezium Connect"]
    DBZ -->|JSON / Avro Events| K["Apache Kafka (KRaft)"]
    K --> CONS["Python Idempotent Consumer"]
    CONS -->|Hatalı Mesaj| DLQ["Dead Letter Queue (DLQ)"]
```

## Kurulum ve Çalıştırma

1. Altyapıyı başlatın:
   ```bash
   cd labs/02-zero-downtime-cdc-pipeline
   docker compose up -d
   ```

2. Debezium PostgreSQL konnektörünü kaydedin:
   ```bash
   curl -i -X POST -H "Accept:application/json" -H "Content-Type:application/json" \
     http://localhost:8083/connectors/ -d @register-connector.json
   ```

3. Python tüketiciyi başlatın (opsiyonel `pip install kafka-python`):
   ```bash
   python consumer.py
   ```

4. PostgreSQL üzerinde canlı bir işlem yapın ve olayın milisaniyeler içinde Kafka'ya düştüğünü gözlemleyin:
   ```bash
   docker exec -it cdc-postgres psql -U postgres -d shop -c \
     "INSERT INTO orders (customer_id, total_amount, status) VALUES (1, 1499.90, 'PAID');"
   ```
