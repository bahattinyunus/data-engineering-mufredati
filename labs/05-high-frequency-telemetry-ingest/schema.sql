CREATE DATABASE IF NOT EXISTS telemetry;

CREATE TABLE IF NOT EXISTS telemetry.uav_sensors
(
    event_time      DateTime64(3, 'UTC') CODEC(DoubleDelta, ZSTD(1)),
    vehicle_id      LowCardinality(String),
    altitude_m      Float32 CODEC(Gorilla, ZSTD(1)),
    airspeed_ms     Float32 CODEC(Gorilla, ZSTD(1)),
    battery_volt    Float32 CODEC(Gorilla, ZSTD(1)),
    imu_vibration_g Float32 CODEC(Gorilla, ZSTD(1)),
    is_anomaly      UInt8   CODEC(T64, ZSTD(1))
)
ENGINE = MergeTree
PARTITION BY toYYYYMMDD(event_time)
ORDER BY (vehicle_id, event_time)
TTL toDateTime(event_time) + INTERVAL 30 DAY;

-- 1 saniyelik otomatik özetleme (Materialized View)
CREATE TABLE IF NOT EXISTS telemetry.uav_sensors_1s
(
    bucket_sec      DateTime('UTC'),
    vehicle_id      LowCardinality(String),
    avg_altitude_m  Float64,
    max_vibration_g Float32,
    min_battery_v   Float32,
    anomaly_count   UInt64
)
ENGINE = SummingMergeTree
ORDER BY (vehicle_id, bucket_sec);

CREATE MATERIALIZED VIEW IF NOT EXISTS telemetry.mv_uav_sensors_1s
TO telemetry.uav_sensors_1s
AS
SELECT
    toStartOfSecond(event_time) AS bucket_sec,
    vehicle_id,
    avg(altitude_m)             AS avg_altitude_m,
    max(imu_vibration_g)        AS max_vibration_g,
    min(battery_volt)           AS min_battery_v,
    sum(is_anomaly)             AS anomaly_count
FROM telemetry.uav_sensors
GROUP BY vehicle_id, bucket_sec;
