from typing import Callable, Generic, TypeVar
from abc import ABC

T = TypeVar("T")

class State(ABC, Generic[T]):

    def __init__(self, initial: T):
        self._state = initial

    @property
    def state(self) -> T:
        return self._state
    
    def is_complete(self) -> bool:
        raise NotImplementedError
    
class Problem(ABC, Generic[T]):

    def initial_state(self) -> State[T]:
        raise NotImplementedError
    
    def successors(self, s: State[T]) -> list[State[T]]:
        raise NotImplementedError
    
    def is_valid(self, s: State[T]) -> bool:
        raise NotImplementedError
    
def backtracking(p: Problem[T], prune: Callable[[State[T], Problem[T]], bool], score: Callable[[State[T], Problem[T]], int]) -> State[T]:
    s: State[T] = p.initial_state()
    best: tuple[State[T], int] = (s, score(s, p))
    stack: list[State[T]] = [s]
    while len(stack) > 0:
        c: State[T] = stack.pop(0)
        if c.is_complete() and p.is_valid(c):
            best_score: int = best[1]
            current_score: int = score(s, p)
            if current_score > best_score:
                best = (c, current_score)
        elif not prune(c, p):
            for sc in p.successors(c):
                stack.insert(0, sc)
    return best[0]
