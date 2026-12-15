# Lab 03: Open Lakehouse (MinIO + Apache Iceberg + DuckDB)

Bu laboratuvarda, bulut sağlayıcı bağımlılığı olmadan (Vendor Lock-in yok) S3 uyumlu **MinIO** üzerinde **Apache Iceberg REST Catalog** ile ACID uyumlu bir Lakehouse kuruyor; **Time Travel**, **Schema Evolution** ve **DuckDB** ile sıfır-kopya analitik sorgulamayı deneyimliyoruz.

## Mimari

```mermaid
flowchart LR
    PY["Python (PyIceberg + PyArrow)"] -->|Metadata CAS| REST["Iceberg REST Catalog"]
    PY -->|Parquet Write| MINIO["MinIO (S3 Compatible)"]
    DUCK["DuckDB Engine"] -->|Direct Read| MINIO
```

## Kurulum ve Çalıştırma

1. MinIO ve Iceberg REST Catalog servislerini başlatın:
   ```bash
   cd labs/03-open-lakehouse-iceberg
   docker compose up -d
   ```
   - MinIO Konsolu: `http://localhost:9001` (`admin` / `password123`)

2. Python bağımlılıklarını kurun ve demoyu çalıştırın:
   ```bash
   pip install -r requirements.txt
   python lakehouse_demo.py
   ```
