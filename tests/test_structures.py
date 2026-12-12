import random

from structures.avl import AVLNode, AVLTree
from structures.bst import BinarySearchTree
from structures.hash_table import HashTableSeparateChaining
from structures.sorted_array import SortedArraySearch


def generate_search_queries(
    inserted_keys: list[int], rng: random.Random, count: int = 100_000
) -> list[int]:
    half = count // 2
    present_pool = inserted_keys
    if len(present_pool) >= half:
        present_queries = rng.sample(present_pool, half)
    else:
        present_queries = [rng.choice(present_pool) for _ in range(half)]

    present_set = set(inserted_keys)
    absent_queries: list[int] = []
    max_u32 = (1 << 32) - 1
    while len(absent_queries) < half:
        candidate = rng.randint(0, max_u32)
        if candidate not in present_set:
            absent_queries.append(candidate)

    queries = present_queries + absent_queries
    rng.shuffle(queries)
    return queries


def verify_avl_invariants(node: AVLNode | None) -> tuple[bool, int]:
    """
    AVL denge koşulunu (|sol_yukseklik - sag_yukseklik| <= 1),
    BST sıralama kuralını ve düğüm yüksekliklerini doğrular.
    Dönüş: (gecerli_mi, alt_agac_yuksekligi_0_tabanli)
    """
    if node is None:
        return True, -1

    left_ok, left_h = verify_avl_invariants(node.left)
    if not left_ok:
        return False, 0

    right_ok, right_h = verify_avl_invariants(node.right)
    if not right_ok:
        return False, 0

    if node.left is not None and node.left.key >= node.key:
        return False, 0
    if node.right is not None and node.right.key <= node.key:
        return False, 0

    if abs(left_h - right_h) > 1:
        return False, 0

    expected_height = 1 + max(left_h, right_h)
    actual_height_0_based = node.height - 1
    if actual_height_0_based != expected_height:
        return False, 0

    return True, expected_height


def run_random_set_tests(num_trials: int = 50, keys_per_trial: int = 300, queries_per_trial: int = 1_000, seed: int = 2026) -> None:
    rng = random.Random(seed)
    max_u32 = (1 << 32) - 1

    for trial in range(1, num_trials + 1):
        keys = rng.sample(range(0, max_u32 + 1), keys_per_trial)
        ref_set = set(keys)

        arr = SortedArraySearch(keys)
        bst = BinarySearchTree()
        avl = AVLTree()
        ht = HashTableSeparateChaining()

        for k in keys:
            bst.insert(k)
            avl.insert(k)
            avl_ok, _ = verify_avl_invariants(avl.root)
            assert avl_ok, f"Deneme {trial}: {k} eklendikten sonra AVL denge/sıralama koşulu bozuldu!"
            ht.insert(k)

        queries = generate_search_queries(keys, rng, count=queries_per_trial)
        for q in queries:
            expected = q in ref_set
            assert arr.search(q) == expected, f"Deneme {trial}: SortedArray hatası (q={q})"
            assert bst.search(q) == expected, f"Deneme {trial}: BST hatası (q={q})"
            assert avl.search(q) == expected, f"Deneme {trial}: AVL hatası (q={q})"
            assert ht.search(q) == expected, f"Deneme {trial}: HashTable hatası (q={q})"

    print(f"Başarılı: {num_trials} rastgele anahtar kümesinde tüm yapılar ve AVL dengesi doğrulandı.")


if __name__ == "__main__":
    run_random_set_tests()