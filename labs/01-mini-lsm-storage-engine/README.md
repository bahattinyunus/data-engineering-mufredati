# Lab 01: Mini LSM-Tree Storage Engine

Bu laboratuvarda, **RocksDB**, **Apache Cassandra** ve **LevelDB** gibi modern yüksek yazma hızlı veritabanlarının temelini oluşturan **LSM-Tree (Log-Structured Merge-Tree)** depolama motorunu sıfırdan, harici bağımlılık olmadan Python ile inşa ediyoruz.

## Mimari Özellikler

- **Write-Ahead Log (WAL):** Her yazma/silme işlemi önce diskteki append-only günlüğe yazılır ve `fsync` ile kalıcılığı garanti edilir. Çökme sonrası yeniden başlatmada MemTable WAL'dan geri yüklenir.
- **MemTable:** RAM üzerinde tutulan anahtar-değer belleği. Eşik değerine (`memtable_limit`) ulaştığında anahtarlara göre sıralanıp diske değişmez (immutable) bir **SSTable** olarak yazılır (Flush).
- **SSTable & Sparse Index:** Sıralı disk dosyası + her $N$ anahtarda bir byte offset tutan seyrek indeks.
- **Bloom Filter:** Bir anahtarın ilgili SSTable içinde *kesinlikle olmadığını* $O(1)$ sürede tespit ederek gereksiz disk okumalarını atlar.
- **Tombstone Silme:** Değişmez dosyalarda silme işlemi özel bir `TOMBSTONE` işareti yazılarak yapılır.
- **Compaction:** Birden fazla SSTable birleştirilir; eski sürümler ve `TOMBSTONE` kayıtları temizlenerek disk alanı geri kazanılır.

## Çalıştırma ve Testler

```bash
cd labs/01-mini-lsm-storage-engine
python -m unittest test_lsm_engine.py -v
```

Örnek kullanım:

```python
from lsm_engine import MiniLSM

db = MiniLSM("./lsm_data", memtable_limit=100)
db.put("user:1", '{"name": "Ada", "role": "architect"}')
print(db.get("user:1"))
db.delete("user:1")
db.compact()
db.close()
```
