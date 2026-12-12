class BSTNode:
    def __init__(self, key: int):
        self.key = key
        self.left: "BSTNode | None" = None
        self.right: "BSTNode | None" = None


class BinarySearchTree:
    def __init__(self):
        self.root: BSTNode | None = None

    def insert(self, key: int) -> None:
        new_node = BSTNode(key)
        if self.root is None:
            self.root = new_node
            return

        curr = self.root
        while True:
            if key < curr.key:
                if curr.left is None:
                    curr.left = new_node
                    return
                curr = curr.left
            elif key > curr.key:
                if curr.right is None:
                    curr.right = new_node
                    return
                curr = curr.right
            else:
                # Aynı anahtar gelirse tekrar ekleme (veya kuralına göre bırak)
                return

    def search(self, target: int) -> bool:
        curr = self.root
        while curr is not None:
            if target == curr.key:
                return True
            if target < curr.key:
                curr = curr.left
            else:
                curr = curr.right
        return False

    def height(self) -> int:
        # Boş ağaç için -1, tek düğümlü (kök) ağaç için 0 döndürür
        if self.root is None:
            return -1

        max_h = 0
        stack: list[tuple[BSTNode, int]] = [(self.root, 0)]
        while stack:
            node, h = stack.pop()
            if h > max_h:
                max_h = h
            if node.left is not None:
                stack.append((node.left, h + 1))
            if node.right is not None:
                stack.append((node.right, h + 1))
        return max_h