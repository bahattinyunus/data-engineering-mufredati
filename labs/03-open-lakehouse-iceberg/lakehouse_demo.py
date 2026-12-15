"""
Open Lakehouse Demoları:
1. Apache Iceberg tablosu oluşturma (MinIO S3 üzerinde)
2. ACID Append & Snapshot üretimi
3. Schema Evolution (veriyi yeniden yazmadan yeni kolon ekleme)
4. Time Travel (önceki snapshot'ı sorgulama)
5. DuckDB ile doğrudan Iceberg analitiği
"""

import pyarrow as pa
from pyiceberg.catalog.rest import RestCatalog
from pyiceberg.schema import Schema
from pyiceberg.types import DoubleType, LongType, NestedField, StringType


def main() -> None:
    catalog = RestCatalog(
        name="local_lakehouse",
        uri="http://localhost:8181",
        **{
            "s3.endpoint": "http://localhost:9000",
            "s3.access-key-id": "admin",
            "s3.secret-access-key": "password123",
            "s3.path-style-access": "true",
        },
    )

    catalog.create_namespace_if_not_exists("analytics")

    schema = Schema(
        NestedField(1, "order_id", LongType(), required=True),
        NestedField(2, "country", StringType(), required=True),
        NestedField(3, "amount", DoubleType(), required=True),
    )

    table_id = "analytics.orders"
    if catalog.table_exists(table_id):
        catalog.drop_table(table_id)

    table = catalog.create_table(table_id, schema=schema)

    # Snapshot 1: İlk veri yüklemesi
    batch_1 = pa.Table.from_pydict(
        {
            "order_id": [101, 102, 103],
            "country": ["TR", "DE", "TR"],
            "amount": [1250.0, 480.5, 920.0],
        }
    )
    table.append(batch_1)
    snap_1 = table.current_snapshot().snapshot_id
    print(f"[Snapshot 1] ID={snap_1} | Satır sayısı={len(table.scan().to_arrow())}")

    # Schema Evolution: Mevcut dosyaları yeniden yazmadan yeni kolon ekle
    with table.update_schema() as update:
        update.add_column("currency", StringType())

    # Snapshot 2: Yeni şema ile ekleme
    batch_2 = pa.Table.from_pydict(
        {
            "order_id": [104, 105],
            "country": ["US", "TR"],
            "amount": [3100.0, 640.0],
            "currency": ["USD", "TRY"],
        }
    )
    table.append(batch_2)
    snap_2 = table.current_snapshot().snapshot_id
    print(f"[Snapshot 2] ID={snap_2} | Güncel tablo:")
    print(table.scan().to_arrow().to_pylist())

    # Time Travel: Snapshot 1'e geri dön
    print(f"\n[Time Travel -> Snapshot 1 ({snap_1})]:")
    print(table.scan(snapshot_id=snap_1).to_arrow().to_pylist())

    # DuckDB ile doğrudan analitik sorgu
    con = table.scan().to_duckdb(table_name="iceberg_orders")
    summary = con.execute(
        "SELECT country, COUNT(*) AS siparis_adedi, SUM(amount) AS toplam_ciro "
        "FROM iceberg_orders GROUP BY country ORDER BY toplam_ciro DESC"
    ).fetchall()
    print("\n[DuckDB Analitik Özet]:", summary)


if __name__ == "__main__":
    main()
