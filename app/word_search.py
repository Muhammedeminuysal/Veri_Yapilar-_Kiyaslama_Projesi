from __future__ import annotations

import argparse
from pathlib import Path
import random
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from structures.avl import AVLTree
from structures.bst import BinarySearchTree
from structures.hash_table import HashTableSeparateChaining
from structures.sorted_array import SortedArraySearch


def word_to_u32_hash(word: str) -> int:
    """Kelimeyi çalıştırmalar arasında sabit kalan 32-bit tamsayıya (FNV-1a) çevirir."""
    h = 0x811C9DC5
    for b in word.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def normalize_word(raw: str) -> str:
    """Satırdaki boşlukları temizler ve Türkçe İ/I harflerini bozmadan küçük harfe çevirir."""
    cleaned = raw.strip()
    if not cleaned:
        return ""
    return cleaned.replace("İ", "i").replace("I", "ı").lower()


def load_wordlist(word_file: Path) -> tuple[list[str], int]:
    """wordlist.txt dosyasını okur, boş satırları atar ve tekrarlayan kelimeleri ayıklar."""
    if not word_file.exists():
        raise FileNotFoundError(
            f"Sözcük dosyası bulunamadı: '{word_file}'. "
            "Dosyayı 'data/wordlist.txt' konumuna koy veya '--file' ile yolunu belirt."
        )

    raw_lines = word_file.read_text(encoding="utf-8", errors="replace").splitlines()
    raw_non_empty = 0
    unique_words: list[str] = []
    seen: set[str] = set()

    for line in raw_lines:
        w = normalize_word(line)
        if not w:
            continue
        raw_non_empty += 1
        if w not in seen:
            seen.add(w)
            unique_words.append(w)

    return unique_words, raw_non_empty


def build_random_queries(
    words: list[str],
    key_set: set[int],
    rng: random.Random,
    query_count: int = 1_000,
) -> list[tuple[str, int]]:
    """Her çalıştırmada rastgele seçilen kelimelerle arama sorguları üretir."""
    half = query_count // 2
    present_sample = rng.sample(words, k=min(half, len(words)))
    while len(present_sample) < half:
        present_sample.append(rng.choice(words))

    queries: list[tuple[str, int]] = [(w, word_to_u32_hash(w)) for w in present_sample]

    while len(queries) < query_count:
        cand = f"bulunmayan_{rng.randrange(0, 100_000_000)}_{rng.randrange(0, 1_000_000)}"
        h = word_to_u32_hash(cand)
        if h not in key_set:
            queries.append((cand, h))

    rng.shuffle(queries)
    return queries


def main() -> None:
    parser = argparse.ArgumentParser(description="wordlist.txt üzerinde 1.000 rastgele arama uygulaması")
    parser.add_argument(
        "--file",
        type=Path,
        default=PROJECT_ROOT / "data" / "wordlist.txt",
        help="Sözcük listesi dosya yolu (varsayılan: data/wordlist.txt)",
    )
    parser.add_argument(
        "--queries",
        type=int,
        default=1_000,
        help="Her çalıştırmada yapılacak rastgele arama sayısı (varsayılan: 1000)",
    )
    args = parser.parse_args()

    rng = random.Random()

    t_load_0 = time.perf_counter()
    words, raw_count = load_wordlist(args.file)
    t_load_1 = time.perf_counter()

    if sys.getrecursionlimit() < 50_000:
        sys.setrecursionlimit(50_000)

    keys = [word_to_u32_hash(w) for w in words]
    key_set = set(keys)
    queries = build_random_queries(words, key_set, rng, query_count=args.queries)

    t_build_0 = time.perf_counter()
    sorted_arr = SortedArraySearch(keys)

    bst = BinarySearchTree()
    for k in keys:
        bst.insert(k)

    avl = AVLTree()
    for k in keys:
        avl.insert(k)

    ht = HashTableSeparateChaining()
    for k in keys:
        ht.insert(k)
    t_build_1 = time.perf_counter()

    print(f"Dosya            : {args.file}")
    print(f"Ham/Benzersiz    : {raw_count:,} satır -> {len(words):,} benzersiz kelime")
    print(f"Yükleme / Kurma  : {t_load_1 - t_load_0:.4f} s yükleme | {t_build_1 - t_build_0:.4f} s yapı kurma")
    print(f"Rastgele Sorgu   : {len(queries):,} adet")
    print(f"Ağaç Yükseklikleri: BST={bst.height()} | AVL={avl.height()}\n")

    structures = [
        ("Sıralı Dizi (Binary Search)", sorted_arr),
        ("BST", bst),
        ("AVL Ağacı", avl),
        ("Özet Tablosu (Separate Chaining)", ht),
    ]

    for label, struct in structures:
        matched_true = 0
        t0 = time.perf_counter()
        for _, q_hash in queries:
            if struct.search(q_hash):
                matched_true += 1
        t1 = time.perf_counter()
        print(f"{label:<34} -> {t1 - t0:.6f} s | Bulunan anahtar: {matched_true}/{len(queries)}")

    print("\nÖrnek ilk 5 rastgele sorgu:")
    for sample_word, sample_hash in queries[:5]:
        found = ht.search(sample_hash)
        print(f"  '{sample_word}' (hash={sample_hash}) -> bulundu={found}")


if __name__ == "__main__":
    main()