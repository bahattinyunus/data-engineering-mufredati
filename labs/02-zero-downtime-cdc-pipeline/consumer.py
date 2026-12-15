"""
Debezium CDC olaylarını tüketen eşgüçlü (Idempotent) ve DLQ destekli örnek tüketici.
"""

import json
import logging
from typing import Any, Dict, Set

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("cdc-consumer")

# Üretimde bu set yerine Redis veya hedef veritabanındaki LSN/Offset tablosu kullanılır.
PROCESSED_LSNS: Set[int] = set()


def process_cdc_event(raw_value: bytes) -> None:
    event: Dict[str, Any] = json.loads(raw_value.decode("utf-8"))
    payload = event.get("payload", event)
    op = payload.get("op")  # c=create, u=update, d=delete, r=snapshot
    source = payload.get("source", {})
    lsn = source.get("lsn")

    if lsn is not None and lsn in PROCESSED_LSNS:
        logger.info("Mükerrer olay atlandı (Idempotent): LSN=%s", lsn)
        return

    before = payload.get("before")
    after = payload.get("after")

    if op in ("c", "r"):
        logger.info("INSERT/SNAPSHOT -> %s", after)
    elif op == "u":
        logger.info("UPDATE -> eski=%s | yeni=%s", before, after)
    elif op == "d":
        logger.info("DELETE -> silinen=%s", before)
    else:
        raise ValueError(f"Desteklenmeyen CDC işlem tipi: {op}")

    if lsn is not None:
        PROCESSED_LSNS.add(lsn)


def main() -> None:
    try:
        from kafka import KafkaConsumer, KafkaProducer
    except ImportError:
        logger.error("Lütfen önce 'pip install kafka-python' komutunu çalıştırın.")
        return

    consumer = KafkaConsumer(
        "shop_cdc.public.orders",
        bootstrap_servers="localhost:9092",
        group_id="analytics-cdc-group",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
    )
    dlq_producer = KafkaProducer(bootstrap_servers="localhost:9092")

    logger.info("CDC olayları dinleniyor: shop_cdc.public.orders")
    for msg in consumer:
        if msg.value is None:
            continue
        try:
            process_cdc_event(msg.value)
            consumer.commit()
        except Exception as exc:
            logger.exception("Olay işlenemedi, DLQ'ya gönderiliyor: %s", exc)
            dlq_producer.send("shop_cdc.dlq", value=msg.value)
            dlq_producer.flush()
            consumer.commit()


if __name__ == "__main__":
    main()
