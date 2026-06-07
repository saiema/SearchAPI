from dataclasses import dataclass
from typing import Any, Callable, Generic
from search_api.genetic.types_and_utils import T, SelectorType, ComparableNumber


@dataclass
class GAConfig(Generic[T]):
    '''
    Configuration class for Genetic Algorithm class `GA`
    '''
    meta_args: dict[str, Any]
    '''
    Meta-arguments, a dictionary of key -> value
    '''
    max_population: int
    '''
    The minimum size of the population
    '''
    min_population: int
    '''
    The maximum size of the population
    '''
    generator: Callable[[dict[str, Any]], T]
    '''
    A generator function, used to generate random individuals
    '''
    mutators: list[tuple[Callable[[dict[str, Any], T], T], float]]
    '''
    A list of mutator functions with an associated probability weight for each one
    the probability weight affects the probability of using a particular mutator,
    the probability to mutate is given by the meta-arguments
    '''
    selectors: list[tuple[Callable[[dict[str, Any], list[T]], list[T]], SelectorType]]
    '''
    A list of selector function, each with atype, the
    type establishes when and how these will be used, see `SelectorType`
    '''
    pairing: Callable[[dict[str, Any], list[T]], list[list[T]]]
    '''
    Pairing function, takes the list of selected individuals for crossover and pairs them
    '''
    crossover: Callable[[dict[str, Any], list[T]], list[T]]
    '''
    The crossover function
    '''
    fitness: Callable[[dict[str, Any], T], ComparableNumber]
    '''
    The fitness function
    '''
    mutation_probability: float
    '''
    The probability of running the mutation process on a child
    '''