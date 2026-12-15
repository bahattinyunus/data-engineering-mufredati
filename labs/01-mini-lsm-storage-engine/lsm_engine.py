"""
Mini LSM-Tree (Log-Structured Merge-Tree) Key-Value Depolama Motoru.

Özellikler:
- Write-Ahead Log (WAL) ile çökme kurtarma (Crash Recovery)
- RAM içi MemTable + eşik aşıldığında sıralı SSTable flush
- Basit Bloom Filter ile gereksiz SSTable okumalarını atlama
- Sparse Index ile SSTable içi hızlı arama
- Tombstone tabanlı silme
- Size-Tiered / Full Compaction ile eski kayıt ve tombstone temizliği
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TOMBSTONE = "__LSM_TOMBSTONE__"


class SimpleBloomFilter:
    """Hafif, sıfır bağımlılıklı Bloom Filter implementasyonu."""

    def __init__(self, size: int = 1024, hash_count: int = 3) -> None:
        self.size = size
        self.hash_count = hash_count
        self.bits = bytearray(size)

    def _hashes(self, key: str) -> List[int]:
        encoded = key.encode("utf-8")
        result = []
        for i in range(self.hash_count):
            digest = hashlib.blake2b(encoded, digest_size=8, person=f"bf{i}".encode()).digest()
            result.append(int.from_bytes(digest, "big") % self.size)
        return result

    def add(self, key: str) -> None:
        for idx in self._hashes(key):
            self.bits[idx] = 1

    def might_contain(self, key: str) -> bool:
        return all(self.bits[idx] == 1 for idx in self._hashes(key))


class SSTable:
    """Değişmez (Immutable), anahtar sırasına göre dizilmiş disk tablosu."""

    def __init__(self, path: Path, index_interval: int = 16) -> None:
        self.path = path
        self.index_interval = index_interval
        self.sparse_index: List[Tuple[str, int]] = []
        self.bloom = SimpleBloomFilter()
        self._load_metadata()

    def _load_metadata(self) -> None:
        if not self.path.exists():
            return
        with self.path.open("rb") as f:
            row_idx = 0
            while True:
                offset = f.tell()
                line = f.readline()
                if not line:
                    break
                key, _ = json.loads(line.decode("utf-8"))
                self.bloom.add(key)
                if row_idx % self.index_interval == 0:
                    self.sparse_index.append((key, offset))
                row_idx += 1

    @classmethod
    def write_from_items(
        cls, path: Path, items: List[Tuple[str, str]], index_interval: int = 16
    ) -> "SSTable":
        tmp_path = path.with_suffix(".sst.tmp")
        with tmp_path.open("wb") as f:
            for key, value in items:
                payload = json.dumps([key, value], ensure_ascii=False) + "\n"
                f.write(payload.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
        return cls(path, index_interval=index_interval)

    def get(self, target_key: str) -> Tuple[bool, Optional[str]]:
        """Anahtarı arar. (bulundu_mu, değer_veya_TOMBSTONE) döner."""
        if not self.bloom.might_contain(target_key):
            return False, None

        if not self.sparse_index:
            return False, None

        # Sparse index üzerinde ikili arama (binary search)
        lo, hi = 0, len(self.sparse_index) - 1
        start_offset = 0
        while lo <= hi:
            mid = (lo + hi) // 2
            mid_key, mid_offset = self.sparse_index[mid]
            if mid_key == target_key:
                start_offset = mid_offset
                break
            elif mid_key < target_key:
                start_offset = mid_offset
                lo = mid + 1
            else:
                hi = mid - 1

        with self.path.open("rb") as f:
            f.seek(start_offset)
            for line in f:
                key, value = json.loads(line.decode("utf-8"))
                if key == target_key:
                    return True, value
                if key > target_key:
                    return False, None
        return False, None

    def iter_items(self):
        with self.path.open("rb") as f:
            for line in f:
                key, value = json.loads(line.decode("utf-8"))
                yield key, value


class MiniLSM:
    """Basit ama tam işlevsel LSM-Tree Key-Value depolama motoru."""

    def __init__(self, data_dir: str | Path, memtable_limit: int = 100) -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.memtable_limit = memtable_limit
        self.wal_path = self.data_dir / "wal.log"
        self.memtable: Dict[str, str] = {}
        self.sstables: List[SSTable] = []
        self._next_sst_id = 1

        self._load_existing_sstables()
        self._recover_from_wal()

    def _load_existing_sstables(self) -> None:
        sst_files = sorted(self.data_dir.glob("sstable_*.sst"))
        for path in sst_files:
            self.sstables.append(SSTable(path))
            try:
                num = int(path.stem.split("_")[1])
                self._next_sst_id = max(self._next_sst_id, num + 1)
            except (IndexError, ValueError):
                pass

    def _recover_from_wal(self) -> None:
        if not self.wal_path.exists():
            return
        with self.wal_path.open("rb") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                record = json.loads(line.decode("utf-8"))
                self.memtable[record["k"]] = record["v"]

    def _append_wal(self, key: str, value: str) -> None:
        with self.wal_path.open("ab") as f:
            entry = json.dumps({"k": key, "v": value}, ensure_ascii=False) + "\n"
            f.write(entry.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())

    def put(self, key: str, value: str) -> None:
        self._append_wal(key, value)
        self.memtable[key] = value
        if len(self.memtable) >= self.memtable_limit:
            self.flush()

    def delete(self, key: str) -> None:
        self.put(key, TOMBSTONE)

    def get(self, key: str) -> Optional[str]:
        # 1. Önce RAM'deki MemTable'a bak (en güncel katman)
        if key in self.memtable:
            val = self.memtable[key]
            return None if val == TOMBSTONE else val

        # 2. SSTable'ları en yeniden en eskiye doğru tara
        for sst in reversed(self.sstables):
            found, val = sst.get(key)
            if found:
                return None if val == TOMBSTONE else val
        return None

    def flush(self) -> None:
        if not self.memtable:
            return
        sorted_items = sorted(self.memtable.items(), key=lambda x: x[0])
        sst_path = self.data_dir / f"sstable_{self._next_sst_id:06d}.sst"
        self._next_sst_id += 1

        sst = SSTable.write_from_items(sst_path, sorted_items)
        self.sstables.append(sst)
        self.memtable.clear()

        # WAL güvenli şekilde sıfırlanır
        if self.wal_path.exists():
            self.wal_path.unlink()

    def compact(self) -> None:
        """Tüm SSTable'ları tek bir temiz SSTable içinde birleştirir ve Tombstone'ları siler."""
        if len(self.sstables) <= 1 and not self.memtable:
            return

        merged: Dict[str, str] = {}
        # Eskiden yeniye okuyarak en güncel değeri koru
        for sst in self.sstables:
            for k, v in sst.iter_items():
                merged[k] = v

        # Tombstone kayıtlarını kalıcı olarak temizle
        live_items = sorted(
            ((k, v) for k, v in merged.items() if v != TOMBSTONE),
            key=lambda x: x[0],
        )

        old_sstables = list(self.sstables)
        new_sstables: List[SSTable] = []

        if live_items:
            sst_path = self.data_dir / f"sstable_{self._next_sst_id:06d}.sst"
            self._next_sst_id += 1
            new_sstables.append(SSTable.write_from_items(sst_path, live_items))

        self.sstables = new_sstables
        for old in old_sstables:
            if old.path.exists():
                old.path.unlink()

    def close(self) -> None:
        self.flush()
