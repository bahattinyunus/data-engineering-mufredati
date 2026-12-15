"""
Yüksek Frekanslı İHA/Otonom Sistem Telemetri Üreticisi & Kayan Pencere Z-Score Anomali Dedektörü.
ClickHouse HTTP arayüzüne JSONEachRow formatında toplu (batched) yazım yapar.
"""

from __future__ import annotations

import json
import math
import random
import time
from collections import deque
from datetime import datetime, timezone
from typing import Deque, Dict, List

import requests

CLICKHOUSE_URL = "http://localhost:8123/"
VEHICLES = ["UAV-01", "UAV-02", "UAV-03"]


class RollingZScoreDetector:
    """Edge tarafında düşük gecikmeli Z-Score anomali tespiti."""

    def __init__(self, window_size: int = 50, threshold: float = 3.5) -> None:
        self.window: Deque[float] = deque(maxlen=window_size)
        self.threshold = threshold

    def update_and_check(self, value: float) -> bool:
        if len(self.window) < 20:
            self.window.append(value)
            return False
        mean = sum(self.window) / len(self.window)
        variance = sum((x - mean) ** 2 for x in self.window) / len(self.window)
        std = math.sqrt(variance) or 1e-6
        z_score = abs((value - mean) / std)
        is_anomaly = z_score > self.threshold
        if not is_anomaly:
            self.window.append(value)
        return is_anomaly


def send_batch(rows: List[Dict]) -> None:
    payload = "\n".join(json.dumps(r) for r in rows)
    resp = requests.post(
        CLICKHOUSE_URL,
        params={"query": "INSERT INTO telemetry.uav_sensors FORMAT JSONEachRow"},
        data=payload.encode("utf-8"),
        timeout=5,
    )
    resp.raise_for_status()


def main(total_batches: int = 20, batch_size: int = 500) -> None:
    detectors = {v: RollingZScoreDetector() for v in VEHICLES}
    total_sent = 0
    total_anomalies = 0

    for batch_idx in range(total_batches):
        rows: List[Dict] = []
        now = datetime.now(timezone.utc)
        for _ in range(batch_size):
            vid = random.choice(VEHICLES)
            vibration = random.gauss(0.35, 0.05)
            # %0.5 oranında motor/pervane titreşim anomalisi enjekte et
            if random.random() < 0.005:
                vibration += random.uniform(1.5, 3.0)

            is_anom = detectors[vid].update_and_check(vibration)
            if is_anom:
                total_anomalies += 1

            rows.append(
                {
                    "event_time": now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                    "vehicle_id": vid,
                    "altitude_m": round(random.gauss(1200.0, 4.5), 2),
                    "airspeed_ms": round(random.gauss(28.0, 1.2), 2),
                    "battery_volt": round(random.gauss(23.8, 0.15), 2),
                    "imu_vibration_g": round(vibration, 4),
                    "is_anomaly": 1 if is_anom else 0,
                }
            )

        try:
            send_batch(rows)
            total_sent += len(rows)
        except Exception as exc:
            print(f"[Batch {batch_idx + 1}] ClickHouse erişilemedi (yerel simülasyon): {exc}")
            total_sent += len(rows)

        time.sleep(0.1)

    print(f"Tamamlandı: {total_sent} telemetri kaydı üretildi, {total_anomalies} anomali yakalandı.")


if __name__ == "__main__":
    main()
