from typing import TypeVar, Generic, Callable, List

T = TypeVar("T")

class MinHeap(Generic[T]):
    '''
    A 'generic' Min Heap
    '''

    def __init__(self, compare_to: Callable[[T, T], int], from_l: List[T] | None = None):
        '''
        Initializes a new heap for a type 'T' and a
        'compare_to' function to be able to compare two values of
        type 'T'
        '''
        self.heap: List[T] = list(from_l) if from_l is not None else []
        self.compare_to = compare_to
        if from_l is not None:
            # bottom-up heapify
            for i in range((len(self.heap) - 1) // 2, -1, -1):
                self._bubble_down(i)


    def insert(self, x: T) -> None:
        '''
        Inserts a new value 'x' into the heap
        '''
        self.heap.append(x)
        self._bubble_up(len(self.heap) - 1)

    def extract_min(self) -> T:
        '''
        Removes and returns the minimum value from this heap
        '''
        if len(self.heap) == 0:
            raise IndexError("extract_min from empty heap")

        min_val = self.heap[0] # The minimum value is guarantee to be in the top
        last = self.heap.pop()

        # If the heap has one more element, put the last element at
        # the top and bubble it down to restore the min-heap property
        if len(self.heap) > 0:
            self.heap[0] = last
            self._bubble_down(0)

        return min_val
    
    def is_empty(self) -> bool:
        '''
        Returns whether this heap is empty or not
        '''
        return len(self.heap) == 0

    # Internal: bubble-up
    def _bubble_up(self, i: int) -> None:
        while i > 0:
            p = self._parent(i)
            if self.compare_to(self.heap[i], self.heap[p]) >= 0:
                break
            self.heap[i], self.heap[p] = self.heap[p], self.heap[i]
            i = p

    # Internal: bubble-down
    def _bubble_down(self, i: int) -> None:
        n = len(self.heap)
        while True:
            l = self._left(i)
            r = self._right(i)
            smallest = i

            if l < n and self.compare_to(self.heap[l], self.heap[smallest]) < 0:
                smallest = l
            if r < n and self.compare_to(self.heap[r], self.heap[smallest]) < 0:
                smallest = r

            if smallest == i:
                break

            self.heap[i], self.heap[smallest] = self.heap[smallest], self.heap[i]
            i = smallest

    # Helper index functions
    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left(self, i: int) -> int:
        return 2 * i + 1

    def _right(self, i: int) -> int:
        return 2 * i + 2
    
if __name__ == "__main__":
    def int_compare(a: int, b: int) -> int:
        return a - b

    h = MinHeap[int](int_compare)

    h.insert(5)
    h.insert(2)
    h.insert(8)
    h.insert(1)

    while not h.is_empty():
        print(str(h.extract_min()))