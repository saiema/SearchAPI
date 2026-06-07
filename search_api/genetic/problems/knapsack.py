import random

class Knapsack():

    def __init__(self, objects: int, values: list[int], weights: list[int], W: int):
        self._n = objects
        self._selection = [0] * objects
        if len(values) != objects:
            raise ValueError(f"Invalid size for values {len(values)}, expecting {objects}")
        self._values = values
        if len(weights) != objects:
            raise ValueError(f"Invalid size for weights {len(weights)}, expecting {objects}")
        self._weights = weights
        self._W = W

    def carried_value(self) -> int:
        carried_v: int = 0
        for i in range(0, self._n):
            if i == 1:
                carried_v += self._values[i]
        return carried_v
    
    def carried_weight(self) -> int:
        carried_w: int = 0
        for i in range(0, self._n):
            if i == 1:
                carried_w += self._weights[i]
        return carried_w
    
    def __eq__(self, other) -> bool:
        if other is None:
            return False
        if not isinstance(other, Knapsack):
            return False
        if other._n != self._n:
            return False
        is_equal: bool = True
        i: int = 0
        while i < self._n and is_equal:
            if self._selection[i] != other._selection[i]:
                is_equal = False
            i += 1
        return is_equal
    
    def __repr__(self) -> str:
        s: str = f"selection: {str(self._selection)}"
        v: str = f"values: {str(self._values)}"
        w: str = f"weights: {str(self._weights)}"
        W: str = f"Capacity: {str(self._W)}"
        return f"Knapsack(objects: {self._n}, {s}, {v}, {w}, {W})"
    
    def __str__(self) -> str:
        return f"str(self._selection), cv: {self.carried_value()}, cw: {self.carried_weight()}, W: {self._W}"


    def __len__(self):
        return self._n
		
    def __getitem__(self, i):
        if i < 0 or i >= self._n:
            raise IndexError(f"Invalid index {i} [0 - {self._n - 1}]")
        return self._selection[i]
		
    def __setitem__(self, i, v):
        if i < 0 or i >= self._n:
            raise IndexError(f"Invalid index {i} [0 - {self._n - 1}]")
        if v < 0 or v > 1:
            raise IndexError(f"Invalid value {v}, only 1 and 0 allowed")
        self._selection[i] = v

def generator(**args) -> Knapsack:
    if "W" not in args:
        raise ValueError("argument W is required")
    if "values" not in args:
        raise ValueError("argument values is required")
    if "weights" not in args:
        raise ValueError("argument weights is required")
    W = args["W"]
    values = args["values"]
    weights = args["weights"]
    if not isinstance(W, int):
        raise ValueError("argument W is not an int")
    if not isinstance(values, list):
        raise ValueError("argument values is not a list")
    if not isinstance(weights, list):
        raise ValueError("argument weights is not a list")
    knapsack: Knapsack = Knapsack(len(values), values, weights, W)
    for i in range(0, len(knapsack)):
        result: int = random.choice([0, 1])
        knapsack[i] = result
    return knapsack