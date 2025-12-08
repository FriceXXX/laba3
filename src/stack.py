class Node:
    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node

class Stack:
    def __init__(self):
        self.top = None
        self._size = 0
        self._min_stack = []

    def push(self, x: int) -> None:
        new_node = Node(x, self.top)
        self.top = new_node
        self._size += 1

        if not self._min_stack or x <= self._min_stack[-1]:
            self._min_stack.append(x)

    def pop(self) -> int:
        if self.is_empty():
            raise IndexError("Pop from empty stack")

        value = self.top.value
        self.top = self.top.next
        self._size -= 1

        if value == self._min_stack[-1]:
            self._min_stack.pop()

        return value

    def peek(self) -> int:
        if self.is_empty():
            raise IndexError("Peek from empty stack")
        return self.top.value

    def is_empty(self) -> bool:
        return self.top is None

    def __len__(self) -> int:
        return self._size

    def min(self) -> int:
        if self.is_empty():
            raise IndexError("Min from empty stack")
        return self._min_stack[-1]