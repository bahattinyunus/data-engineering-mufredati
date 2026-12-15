import tempfile
import unittest
from pathlib import Path

from lsm_engine import MiniLSM


class TestMiniLSM(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_basic_put_get_delete(self) -> None:
        db = MiniLSM(self.db_path, memtable_limit=10)
        db.put("k1", "v1")
        db.put("k2", "v2")
        self.assertEqual(db.get("k1"), "v1")
        self.assertEqual(db.get("k2"), "v2")
        self.assertIsNone(db.get("nonexistent"))

        db.put("k1", "v1_updated")
        self.assertEqual(db.get("k1"), "v1_updated")

        db.delete("k1")
        self.assertIsNone(db.get("k1"))

    def test_flush_and_read_across_multiple_sstables(self) -> None:
        db = MiniLSM(self.db_path, memtable_limit=5)
        for i in range(25):
            db.put(f"key_{i:03d}", f"val_{i}")

        self.assertGreaterEqual(len(db.sstables), 5)
        for i in range(25):
            self.assertEqual(db.get(f"key_{i:03d}"), f"val_{i}")

        # Eski bir SSTable'daki anahtarı güncelle ve sil
        db.put("key_002", "val_002_new")
        db.delete("key_003")
        db.flush()

        self.assertEqual(db.get("key_002"), "val_002_new")
        self.assertIsNone(db.get("key_003"))

    def test_compaction_reduces_files_and_cleans_tombstones(self) -> None:
        db = MiniLSM(self.db_path, memtable_limit=4)
        for i in range(12):
            db.put(f"item_{i:02d}", f"v1_{i}")
        db.put("item_00", "v2_0")
        db.delete("item_01")
        db.flush()

        self.assertGreater(len(db.sstables), 1)
        db.compact()

        self.assertEqual(len(db.sstables), 1)
        self.assertEqual(db.get("item_00"), "v2_0")
        self.assertIsNone(db.get("item_01"))
        self.assertEqual(db.get("item_11"), "v1_11")

    def test_crash_recovery_from_wal(self) -> None:
        # Flush etmeden (çökme simülasyonu) yeni bir instance aç
        db1 = MiniLSM(self.db_path, memtable_limit=100)
        db1.put("crash_key_1", "alive_1")
        db1.put("crash_key_2", "alive_2")
        db1.delete("crash_key_2")
        del db1  # close() çağrılmadan ani kapanış

        db2 = MiniLSM(self.db_path, memtable_limit=100)
        self.assertEqual(db2.get("crash_key_1"), "alive_1")
        self.assertIsNone(db2.get("crash_key_2"))


if __name__ == "__main__":
    unittest.main()
