'''
This module contains types used for genetic algorithms
'''

from enum import Enum
import time
from typing import TypeAlias, TypeVar


T = TypeVar("T")
ComparableNumber: TypeAlias = int | float

class SelectorType(Enum):
        '''
        Enumeration defining the three types of selectors that can be used
        '''
        PAIRING = 1
        '''
        Selector will be used to obtain parents
        '''
        ELITISM = 2
        '''
        Selector will be use to select individuals that will go directly to the next generation
        '''
        CULLING = 3
        '''
        Selector will be used to select which individuals to remove from a population
        '''

class StopWatch():
    '''
    A simple StopWatch class
    '''

    _SECONDS_IN_NS: int = 1000000000

    def __init__(self):
        self._running: bool = False
        self._time: int = 0
        self._total_time: int = 0

    def start(self):
        '''
        Starts the StopWatch
        '''
        if self._running:
            raise ValueError("Can't start since it's already running")
        self._time = time.perf_counter_ns()
        self._running = True

    def lap(self) -> float:
        '''
        Counts a lap on the clock, updating the elapsed time without stopping the clock
        returns the lap in seconds
        '''
        if not self._running:
             raise ValueError("StopWatch is not running")
        current_time: int = time.perf_counter_ns()
        lap: int = current_time - self._time
        self._total_time += lap
        self._time = current_time
        return self.to_seconds(lap)
    
    def stop(self):
         '''
         Stops the StopWatch
         '''
         if not self._running:
              raise ValueError("StopWatch is not running")
         self._total_time += time.perf_counter_ns() - self._time
         self._running = False

    def to_seconds(self, ns: int = -1) -> float:
        '''
        Return the elapsed time in seconds
        '''
        ns_to_use: int = ns if ns >= 0 else self._total_time
        return ns_to_use / self._SECONDS_IN_NS
    
    def to_minutes(self, ns: int = -1) -> float:
        '''
        Return the elapsed time in minutes
        '''
        ns_to_use: int = ns if ns >= 0 else self._total_time
        return self.to_seconds(ns_to_use) / 60
    
    def to_hours(self, ns: int = -1) -> float:
        '''
        Return the elapsed time in hours
        '''
        ns_to_use: int = ns if ns >= 0 else self._total_time
        return self.to_minutes(ns_to_use) / 60