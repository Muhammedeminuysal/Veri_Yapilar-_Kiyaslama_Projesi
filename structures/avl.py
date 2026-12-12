class AVLNode:
    def __init__(self, key: int):
        self.key = key
        self.height = 1
        self.left: "AVLNode | None" = None
        self.right: "AVLNode | None" = None


class AVLTree:
    def __init__(self):
        self.root: AVLNode | None = None

    def _node_height(self, node: AVLNode | None) -> int:
        return node.height if node is not None else 0

    def _update_height(self, node: AVLNode) -> None:
        node.height = 1 + max(self._node_height(node.left), self._node_height(node.right))

    def _balance_factor(self, node: AVLNode | None) -> int:
        if node is None:
            return 0
        return self._node_height(node.left) - self._node_height(node.right)

    def _rotate_right(self, y: AVLNode) -> AVLNode:
        x = y.left
        assert x is not None
        t2 = x.right

        x.right = y
        y.left = t2

        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x: AVLNode) -> AVLNode:
        y = x.right
        assert y is not None
        t2 = y.left

        y.left = x
        x.right = t2

        self._update_height(x)
        self._update_height(y)
        return y

    def _insert_rec(self, node: AVLNode | None, key: int) -> AVLNode:
        if node is None:
            return AVLNode(key)

        if key < node.key:
            node.left = self._insert_rec(node.left, key)
        elif key > node.key:
            node.right = self._insert_rec(node.right, key)
        else:
            return node

        self._update_height(node)
        bf = self._balance_factor(node)

        # Sol ağır durumlar (LL ve LR)
        if bf > 1:
            if self._balance_factor(node.left) < 0:
                node.left = self._rotate_left(node.left)  # LR ilk adım
            return self._rotate_right(node)  # LL veya LR ikinci adım

        # Sağ ağır durumlar (RR ve RL)
        if bf < -1:
            if self._balance_factor(node.right) > 0:
                node.right = self._rotate_right(node.right)  # RL ilk adım
            return self._rotate_left(node)  # RR veya RL ikinci adım

        return node

    def insert(self, key: int) -> None:
        self.root = self._insert_rec(self.root, key)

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
        # Boş ağaç için -1, tek düğümlü ağaç için 0 olacak şekilde hizalı yükseklik
        return self.root.height - 1 if self.root is not None else -1