'''
In this module we define `Problem` and `Action`
interfaces, together with a `State` class.
These help define a search-based problem with:

1. An initial state
2. A way to check whether a state is a solution
3. A way to obtain successor states
'''

from __future__ import annotations   # <-- For forward references in type hints

from typing import Generic, TypeVar
from abc import ABC, abstractmethod

T = TypeVar("T")


class State(Generic[T]):
    '''
    Represents a particular configuration of a search-based problem.
    Each state stores:
    - its own information (`info`)
        This information must be immutable, do not modify it once set
    - an optional parent state, from which it was generated
    - an optional string representing the action from which this
      state was created
    '''

    def __init__(self, info: T):
        self._info = info
        self._parent: State[T] | None = None
        self._from_action: str | None = None

    @property
    def info(self) -> T:
        '''Returns the information associated with this state.'''
        return self._info

    @property
    def parent(self) -> State[T] | None:
        '''Returns the parent of this state, or `None` if it has none.'''
        return self._parent
    
    @property
    def from_action(self) -> str | None:
        '''Returns the action from which this state was created'''
        return self._from_action

    def set_parent_and_action(self, p: State[T], action: str) -> None:
        '''Defines the parent state from which this state was generated.'''
        if self._parent is not None:
            raise ValueError("Parent already set and cannot be changed.")
        self._parent = p
        self._from_action = action

    def __hash__(self) -> int:
        '''
        Returns a hash for this state.
        By default, states are hashed using their `info`.
        '''
        return hash(self._info)

    def __eq__(self, other: object) -> bool:
        '''
        Returns whether `other` is a state with the same `info`.
        '''
        if not isinstance(other, State):
            return False
        return self._info == other._info

    def __repr__(self) -> str:
        '''
        Returns a debug-like string representation.
        '''
        parent_info = self._parent.info if self._parent else None
        return f"State(info={self._info!r}, parent_info={parent_info!r}, from_action={self.from_action})"


class Action(Generic[T], ABC):
    '''
    Defines an action that can be applied to a state
    to obtain successor states.
    '''

    @abstractmethod
    def is_applicable(self, s: State[T]) -> bool:
        '''Returns whether this action can be applied to state `s`.'''
        raise NotImplementedError

    @abstractmethod
    def apply(self, s: State[T]) -> list[State[T]]:
        '''Returns all successor states obtained by applying this action.'''
        raise NotImplementedError
    
    @property
    @abstractmethod
    def name(self) -> str:
        '''Returns the name of this action, e.g.: fill Jar A'''
        raise NotImplementedError


class Problem(Generic[T], ABC):
    '''
    Defines a search-based problem with:
    1. An initial state
    2. A way to determine whether a state is a solution
    3. A set of actions that can be applied to states
    '''

    @property
    @abstractmethod
    def initial_state(self) -> State[T]:
        '''Returns the initial state of this problem.'''
        raise NotImplementedError

    @abstractmethod
    def is_solution(self, s: State[T]) -> bool:
        '''Returns `True` iff state `s` is considered a solution.'''
        raise NotImplementedError

    @property
    @abstractmethod
    def actions(self) -> list[Action[T]]:
        '''Returns all actions associated with this problem.'''
        raise NotImplementedError

    def get_successors(self, s: State[T]) -> list[State[T]]:
        '''
        Returns all possible successors of state `s`.

        All successors `ss` will have `s` as a parent.

        No successors are returned if:
        1. `s` is already a solution
        2. No action is applicable to `s`
        '''
        if self.is_solution(s):
            return []

        successors: set[State[T]] = set()

        for action in self.actions:
            if action.is_applicable(s):
                for ss in action.apply(s):
                    ss.set_parent_and_action(s, action.name)
                    successors.add(ss)

        return list(successors)