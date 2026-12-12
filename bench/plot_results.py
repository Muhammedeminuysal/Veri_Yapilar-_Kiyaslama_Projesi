import csv
import math
import os
import matplotlib.pyplot as plt


LABELS = {
    "sorted_array": "Sıralı Dizi (İkili Arama)",
    "bst": "İkili Arama Ağacı (BST)",
    "avl": "AVL Ağacı",
    "hash_table": "Özet Tablosu (Separate Chaining)",
}


def load_results(csv_path: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                "structure": r["structure"],
                "order_type": r["order_type"],
                "n": int(r["n"]),
                "repeats": int(r["repeats"]),
                "insert_s": float(r["insert_time_mean_s"]),
                "search_s": float(r["search_time_mean_s"]),
                "height": float(r["height_mean"]),
            })
    return rows


def plot_metric_by_order(
    rows: list[dict[str, object]],
    order_type: str,
    metric_key: str,
    title: str,
    ylabel: str,
    out_path: str,
    skip_sorted_array_insert: bool = False,
) -> None:
    plt.figure(figsize=(9, 5.5))
    structures = ["sorted_array", "bst", "avl", "hash_table"]

    for st in structures:
        if skip_sorted_array_insert and st == "sorted_array":
            continue
        sub = sorted(
            [r for r in rows if r["order_type"] == order_type and r["structure"] == st],
            key=lambda x: int(x["n"]),
        )
        if not sub:
            continue
        xs = [int(r["n"]) for r in sub]
        ys = [float(r[metric_key]) for r in sub]
        plt.plot(xs, ys, marker="o", linewidth=2, label=LABELS.get(st, st))

    plt.xscale("log")
    plt.xlabel("Eleman Sayısı n (logaritmik ölçek)")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def plot_heights(rows: list[dict[str, object]], out_path: str) -> None:
    plt.figure(figsize=(9, 5.5))
    combos = [
        ("bst", "random", "BST (Rastgele)", "-"),
        ("bst", "ascending", "BST (Artan)", "--"),
        ("avl", "random", "AVL (Rastgele)", "-"),
        ("avl", "ascending", "AVL (Artan)", "--"),
    ]
    for st, ot, label, style in combos:
        sub = sorted(
            [r for r in rows if r["structure"] == st and r["order_type"] == ot and float(r["height"]) >= 0],
            key=lambda x: int(x["n"]),
        )
        xs = [int(r["n"]) for r in sub]
        ys = [float(r["height"]) for r in sub]
        plt.plot(xs, ys, marker="s", linestyle=style, linewidth=2, label=label)

    plt.xscale("log")
    plt.xlabel("Eleman Sayısı n (logaritmik ölçek)")
    plt.ylabel("Ortalama Ağaç Yüksekliği")
    plt.title("BST ve AVL Ağaç Yükseklikleri (Rastgele vs. Artan)")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def export_theoretical_ratios(rows: list[dict[str, object]], out_csv: str) -> None:
    fieldnames = [
        "structure",
        "order_type",
        "n",
        "insert_s",
        "search_s",
        "insert_over_n",
        "insert_over_nlogn",
        "insert_over_n2",
        "search_over_logn",
        "search_over_n",
    ]
    out_rows: list[dict[str, object]] = []

    for r in sorted(rows, key=lambda x: (str(x["order_type"]), str(x["structure"]), int(x["n"]))):
        n = int(r["n"])
        ins = float(r["insert_s"])
        srch = float(r["search_s"])
        logn = math.log2(n) if n > 1 else 1.0

        out_rows.append({
            "structure": r["structure"],
            "order_type": r["order_type"],
            "n": n,
            "insert_s": f"{ins:.6f}",
            "search_s": f"{srch:.6f}",
            "insert_over_n": f"{ins / n:.9e}",
            "insert_over_nlogn": f"{ins / (n * logn):.9e}",
            "insert_over_n2": f"{ins / (n * n):.9e}",
            "search_over_logn": f"{srch / logn:.9e}",
            "search_over_n": f"{srch / n:.9e}",
        })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)


def main() -> None:
    csv_path = "results/benchmark_results.csv"
    out_dir = "results/plots"
    os.makedirs(out_dir, exist_ok=True)

    rows = load_results(csv_path)

    plot_metric_by_order(
        rows,
        order_type="random",
        metric_key="insert_s",
        title="Rastgele Girdide Ekleme Süresi vs. n",
        ylabel="Ortalama Ekleme Süresi (s)",
        out_path=f"{out_dir}/insert_random.png",
        skip_sorted_array_insert=True,
    )
    plot_metric_by_order(
        rows,
        order_type="ascending",
        metric_key="insert_s",
        title="Artan Girdide Ekleme Süresi vs. n (BST ≤ 20.000)",
        ylabel="Ortalama Ekleme Süresi (s)",
        out_path=f"{out_dir}/insert_ascending.png",
        skip_sorted_array_insert=True,
    )
    plot_metric_by_order(
        rows,
        order_type="random",
        metric_key="search_s",
        title="Rastgele Girdide Arama Süresi vs. n (100.000 Sorgu)",
        ylabel="Ortalama Arama Süresi (s)",
        out_path=f"{out_dir}/search_random.png",
    )
    plot_metric_by_order(
        rows,
        order_type="ascending",
        metric_key="search_s",
        title="Artan Girdide Arama Süresi vs. n (100.000 Sorgu, BST ≤ 20.000)",
        ylabel="Ortalama Arama Süresi (s)",
        out_path=f"{out_dir}/search_ascending.png",
    )
    plot_heights(rows, out_path=f"{out_dir}/tree_heights.png")
    export_theoretical_ratios(rows, out_csv="results/theoretical_ratios.csv")

    print("Grafikler 'results/plots/' altına, oran tablosu 'results/theoretical_ratios.csv' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()