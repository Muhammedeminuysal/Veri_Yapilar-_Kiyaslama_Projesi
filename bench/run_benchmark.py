import csv
import os
import random
import statistics
import sys
import time

from structures.avl import AVLTree
from structures.bst import BinarySearchTree
from structures.hash_table import HashTableSeparateChaining
from structures.sorted_array import SortedArraySearch
from tests.test_structures import generate_search_queries

# Artan BST için üst sınır 20.000 olduğundan 20.000'i de kapsayacak şekilde tanımlandı
SIZES = [1_000, 5_000, 10_000, 20_000, 50_000, 100_000, 500_000, 1_000_000]
BST_ASC_MAX_N = 20_000
REPEATS = 5
QUERIES_COUNT = 100_000
MAX_U32 = (1 << 32) - 1


def generate_keys(n: int, order_type: str, rng: random.Random) -> list[int]:
    if order_type == "random":
        # 32-bit işaretsiz tamsayı aralığından n adet anahtar üret
        return [rng.randint(0, MAX_U32) for _ in range(n)]
    if order_type == "ascending":
        # Artan sırayla anahtarlar
        step = max(1, MAX_U32 // max(1, n))
        keys = [min(MAX_U32, i * step) for i in range(n)]
        # Tam artan sıra garantisi için küçük adımlı sıralı değerler
        if n <= MAX_U32:
            keys = list(range(n))
        return keys
    raise ValueError(f"Bilinmeyen girdi türü: {order_type}")


def run_all_benchmarks(output_csv: str = "results/benchmark_results.csv") -> None:
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    rng = random.Random(2026)

    # Özyineleme sınırını AVL için rahat seviyeye çek
    if sys.getrecursionlimit() < 50_000:
        sys.setrecursionlimit(50_000)

    fieldnames = [
        "structure",
        "order_type",
        "n",
        "repeats",
        "insert_time_mean_s",
        "insert_time_std_s",
        "search_time_mean_s",
        "search_time_std_s",
        "height_mean",
    ]

    rows: list[dict[str, object]] = []

    for order_type in ("random", "ascending"):
        for n in SIZES:
            # 20.000 yalnızca artan BST sınırını test etmek için eklendi;
            # standart ödev boyutları 1k, 5k, 10k, 50k, 100k, 500k, 1M'dir.
            if n == 20_000 and order_type == "random":
                continue

            print(f"--- Girdi türü: {order_type} | n = {n} ---")

            for rep in range(REPEATS):
                keys = generate_keys(n, order_type, rng)
                queries = generate_search_queries(keys, rng, count=QUERIES_COUNT)

                # 1) Sıralı Dizi (kurulum ölçüm dışında, yalnızca arama ölçülür)
                arr = SortedArraySearch(keys)
                t0 = time.perf_counter()
                for q in queries:
                    arr.search(q)
                t1 = time.perf_counter()
                rows.append({
                    "_struct": "sorted_array",
                    "_order": order_type,
                    "_n": n,
                    "_rep": rep,
                    "insert_s": 0.0,
                    "search_s": t1 - t0,
                    "height": -1.0,
                })

                # 2) BST (artan eklemede üst sınır 20.000)
                if not (order_type == "ascending" and n > BST_ASC_MAX_N):
                    bst = BinarySearchTree()
                    t0 = time.perf_counter()
                    for k in keys:
                        bst.insert(k)
                    t1 = time.perf_counter()
                    insert_dt = t1 - t0

                    t2 = time.perf_counter()
                    for q in queries:
                        bst.search(q)
                    t3 = time.perf_counter()
                    search_dt = t3 - t2

                    rows.append({
                        "_struct": "bst",
                        "_order": order_type,
                        "_n": n,
                        "_rep": rep,
                        "insert_s": insert_dt,
                        "search_s": search_dt,
                        "height": float(bst.height()),
                    })

                # 3) AVL Ağacı
                avl = AVLTree()
                t0 = time.perf_counter()
                for k in keys:
                    avl.insert(k)
                t1 = time.perf_counter()
                insert_dt = t1 - t0

                t2 = time.perf_counter()
                for q in queries:
                    avl.search(q)
                t3 = time.perf_counter()
                search_dt = t3 - t2

                rows.append({
                    "_struct": "avl",
                    "_order": order_type,
                    "_n": n,
                    "_rep": rep,
                    "insert_s": insert_dt,
                    "search_s": search_dt,
                    "height": float(avl.height()),
                })

                # 4) Özet Tablosu (Separate Chaining, load factor > 0.75 -> 2x)
                ht = HashTableSeparateChaining()
                t0 = time.perf_counter()
                for k in keys:
                    ht.insert(k)
                t1 = time.perf_counter()
                insert_dt = t1 - t0

                t2 = time.perf_counter()
                for q in queries:
                    ht.search(q)
                t3 = time.perf_counter()
                search_dt = t3 - t2

                rows.append({
                    "_struct": "hash_table",
                    "_order": order_type,
                    "_n": n,
                    "_rep": rep,
                    "insert_s": insert_dt,
                    "search_s": search_dt,
                    "height": -1.0,
                })

    # (structure, order_type, n) bazında özetle
    grouped: dict[tuple[str, str, int], list[dict[str, float]]] = {}
    for r in rows:
        key = (str(r["_struct"]), str(r["_order"]), int(r["_n"]))
        grouped.setdefault(key, []).append({
            "insert_s": float(r["insert_s"]),
            "search_s": float(r["search_s"]),
            "height": float(r["height"]),
        })

    summary_rows: list[dict[str, object]] = []
    for (st, ot, n_val), items in sorted(grouped.items()):
        ins_vals = [x["insert_s"] for x in items]
        srch_vals = [x["search_s"] for x in items]
        h_vals = [x["height"] for x in items]
        summary_rows.append({
            "structure": st,
            "order_type": ot,
            "n": n_val,
            "repeats": len(items),
            "insert_time_mean_s": f"{statistics.mean(ins_vals):.6f}",
            "insert_time_std_s": f"{statistics.stdev(ins_vals) if len(items) > 1 else 0.0:.6f}",
            "search_time_mean_s": f"{statistics.mean(srch_vals):.6f}",
            "search_time_std_s": f"{statistics.stdev(srch_vals) if len(items) > 1 else 0.0:.6f}",
            "height_mean": f"{statistics.mean(h_vals):.2f}",
        })

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"Ölçümler tamamlandı. Sonuçlar '{output_csv}' dosyasına kaydedildi.")


if __name__ == "__main__":
    run_all_benchmarks()