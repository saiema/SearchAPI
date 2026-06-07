'''
This module contains search-based problem solvers
Particularly an interface for a search-based problem solver
and a simple Breath-First Search implementation for it
'''

from collections import deque

from search_api.problem_search.problems import State, Problem, T
from abc import ABC, abstractmethod
from typing import Generic

class Solver(Generic[T], ABC):
    '''
    A generic solver for search-based problems
    '''

    @abstractmethod
    def solve(self, p: Problem[T]) -> tuple[bool, State[T] | None]:
        '''
        This method takes a search-based problem `p`
        and returns a tuple containing a boolean value
        indicating whether a solution was found for `p` (`True`),
        or no solution was found (`False`).
        When a solution is found, the returned tuple will also contain
        the state `State` representing the solution, if no solution
        was found, the tuple will contain `None` as the solution. 
        '''
        raise NotImplementedError
    
class BSFSolver(Solver[T]):
    '''
    A Breath-First search implementation of interface `Solver`
    '''

    # No particular class state needed
    def __init__(self) -> None:
        super().__init__()
    
    def solve(self, p: Problem[T]) -> tuple[bool, State[T] | None]:
        q: deque[State[T]] = deque()
        q.append(p.initial_state) # appends on the right
        found: bool = False
        solution: State[T] | None = None
        while not found and len(q) > 0:
            current: State[T] = q.popleft() # removed from the left
            if p.is_solution(current):
                found = True
                solution = current
            else:
                for s in p.get_successors(current):
                    q.append(s)
        return (found, solution)