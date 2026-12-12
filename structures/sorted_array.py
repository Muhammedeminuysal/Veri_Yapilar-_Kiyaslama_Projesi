# structures/sorted_array.py
class SortedArraySearch:
    def __init__(self, keys: list[int]):
        # Kurulum (sıralama) ölçüm dışında tutulur
        self.data = sorted(keys)

    def search(self, target: int) -> bool:
        lo, hi = 0, len(self.data) - 1
        while lo <= hi:
            mid = lo + (hi - lo) // 2
            val = self.data[mid]
            if val == target:
                return True
            if val < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False