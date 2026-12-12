class HashTableSeparateChaining:
    def __init__(self, initial_capacity: int = 16, max_load_factor: float = 0.75):
        self.capacity = max(4, initial_capacity)
        self.max_load_factor = max_load_factor
        self.size = 0
        self.buckets: list[list[int]] = [[] for _ in range(self.capacity)]

    def _hash(self, key: int, capacity: int | None = None) -> int:
        cap = capacity if capacity is not None else self.capacity
        # 32-bit anahtarları kovaya dağıtan basit ve hızlı karıştırma (mix)
        x = key & 0xFFFFFFFF
        x ^= x >> 16
        x = (x * 0x7FEB352D) & 0xFFFFFFFF
        x ^= x >> 15
        x = (x * 0x846CA68B) & 0xFFFFFFFF
        x ^= x >> 16
        return x % cap

    def load_factor(self) -> float:
        return self.size / self.capacity

    def _resize(self, new_capacity: int) -> None:
        new_buckets: list[list[int]] = [[] for _ in range(new_capacity)]
        for bucket in self.buckets:
            for key in bucket:
                idx = self._hash(key, new_capacity)
                new_buckets[idx].append(key)
        self.capacity = new_capacity
        self.buckets = new_buckets

    def insert(self, key: int) -> None:
        # Doluluk oranı 0.75'i aşarsa (yeni ekleme sonrası > 0.75 olacaksa) kapasiteyi 2 katına çıkar
        if (self.size + 1) / self.capacity > self.max_load_factor:
            self._resize(self.capacity * 2)

        idx = self._hash(key)
        bucket = self.buckets[idx]
        if key not in bucket:
            bucket.append(key)
            self.size += 1

    def search(self, target: int) -> bool:
        idx = self._hash(target)
        return target in self.buckets[idx]