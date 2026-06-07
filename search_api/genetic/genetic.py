import random
from typing import Callable, Generic, Any
from abc import ABC
from search_api.genetic.types_and_utils import *
from search_api.genetic.config import GAConfig

class GA(ABC, Generic[T]):

    def __init__(self, config: GAConfig[T]):
        self._config: GAConfig[T] = config
        self._population: list[T] = []

    def initialize_population(self) -> list[T]:
        '''
        Returns a population by running the generator function until a minimum population size is achieved
        '''
        while (len(self._population)) < self._config.min_population:
            new_individual: T = self._config.generator(self._config.meta_args)
            self._population.append(new_individual)
        return self._population
    
    def elitism(self, current_generation: list[T], next_generation: list[T]) -> list[T]:
        '''
        This process should be executed to increase the next generation (given as argument)
        to a minimum size by taking individuals from the current generation (given as argument) 
        '''
        elistism_selectors = [s for (s, t) in self._config.selectors if t == SelectorType.ELITISM]
        next_generation_elitism: list[T] = list(next_generation) # create a copy of next generation
        if len(elistism_selectors) > 0:
            elitism_sel = elistism_selectors[0]
            while len(next_generation_elitism) < self._config.min_population:
                to_be_selected: int = self._config.min_population - len(next_generation_elitism)
                selected: list[T] = elitism_sel(self._config.meta_args, current_generation)
                next_generation_elitism.extend(selected[:to_be_selected])
        return next_generation_elitism

    def culling(self, next_generation: list[T]) -> list[T]:
        '''
        This process should be executed to decrease the next generation (given as argument)
        to a maximum size by removing individuals.
        '''
        culling_selectors = [s for (s, t) in self._config.selectors if t == SelectorType.CULLING]
        next_generation_culled: list[T] = list(next_generation) # create a copy
        if len(culling_selectors) > 0:
            culling_sel = culling_selectors[0]
            while len(next_generation_culled) > self._config.max_population:
                to_be_removed: int = len(next_generation_culled) - self._config.max_population
                selected: list[T] = culling_sel(self._config.meta_args, next_generation_culled)
                for culled in selected[:to_be_removed]:
                    next_generation_culled.remove(culled)
        return next_generation_culled

    def selection(self, population: list[T]) -> list[T]:
        '''
        Selects indivividuals for pairing if there is a selector for that, if not it will return an empty list
        '''
        exists: bool = type in [t for (s, t) in self._config.selectors if t == SelectorType.PAIRING]
        selector = None if not exists else [s for (s, t) in self._config.selectors if t == SelectorType.PAIRING][0]
        if exists:
            assert selector is not None
            return selector(self._config.meta_args, population)
        else:
            return []
        
    def pairing(self, selected: list[T]) -> list[list[T]]:
        '''
        Pairs selected individuals for crossover, if there are no Pairing selectors then the
        selected list will be empty and the returned parents will be empty
        '''
        if len(selected) == 0:
            return []
        else:
            return self._config.pairing(self._config.meta_args, selected)
        
    def crossover(self, parents: list[T]) -> list[T]:
        '''
        Executes the crossover function over paired parents
        '''
        if len(parents) == 0:
            return []
        return self._config.crossover(self._config.meta_args, parents)

    def mutate(self, individual: T) -> T:
        '''
        Selects a mutator at random (based on mutators cumulative weights) and applies that mutator to the
        individual
        '''
        if len(self._config.mutators) > 0:
            mutator: Callable[[dict[str, Any], T], T] = random.choices([m for (m, w) in self._config.mutators], cum_weights=[w for (m, w) in self._config.mutators], k=1)[0]
            return mutator(self._config.meta_args, individual)
        else:
            return individual
    
    def best(self, population: list[T]) -> T | None:
        '''
        Returns the best individual from a given population according to their fitness
        '''
        if len(population) == 0:
            return None
        else:
            best: T = population[0]
            best_fitness: ComparableNumber = self._config.fitness(self._config.meta_args, best)
            for i in range(1, len(population)):
                current: T = population[i]
                current_fitness: ComparableNumber = self._config.fitness(self._config.meta_args, current)
                if current_fitness > best_fitness:
                    best = current
                    best_fitness = current_fitness
            return best
        
    def _should_mutate(self) -> bool:
        '''
        Helper function to decide if a child should be mutated or not
        '''
        mutation_prob: float = self._config.mutation_probability
        return mutation_prob == 1 or random.random() < mutation_prob
    
    def search(self, generations: int, timeout: int = 0) -> T | None:
        '''
        Run the genetic algorithm for an amount of generations and within a time limit in seconds
        It may return `None` if the population becomes empty
        '''
        timer: StopWatch = StopWatch()
        population: list[T] = self.initialize_population()
        gen: int = 1
        timer.start()
        while gen <= generations and timer.to_seconds() < timeout:
            next_generation: list[T] = []
            selected_parents: list[T] = self.selection(population)
            paired_parents: list[list[T]] = self.pairing(selected_parents)
            for parents in paired_parents:
                children: list[T] = self.crossover(parents)
                for child in children:
                    child_to_add: T = child
                    if self._should_mutate():
                        child_to_add = self.mutate(child_to_add)
                    next_generation.append(child_to_add)
            next_generation = self.elitism(population, next_generation) # will add to next generation if the size is too small
            next_generation = self.culling(next_generation) # will remove from next generation if the size is too big
            population = next_generation
            gen += 1
        timer.stop()
        return self.best(population)


class GABuilder(Generic[T]):
    '''
    A builder class for `GA` instances for individuals of type `T`
    This builder allows to configure the following values:
    1. max and min population, the range of minimum and maximum population size allowed.
    2. a generator, a function to generate random individuals of type `T`
    3. a list of mutators to mutate individuals, each mutator will have an associated probability weight to be used
    4. a list of selectors to select individuals from the current population, selectors have the following values associated:
        1. The selector function
        2. A priority value, higher priority selectors will be used first
        3. A value determining if the selector will be used for Pairing, Elitism, or Culling
    5. a crossover function that given a list of individuals will return a list of children
    6. a fitness function to evaluate how good an individual is to solve the associated problem
    7. a probability for running the mutation process for a given child
    8. a meta-arguments dictionary (`str -> Any`) to determine meta arguments for `GA`
    '''

    def __init__(self):
        self._meta_args: dict[str, Any] = dict()
        self._max_population: int = -1
        self._min_population: int = -1
        self._mutation_probability: float = -1
        self._initialized: bool = False
        self._generator: Callable[[dict[str, Any]], T] | None = None
        self._mutators: list[tuple[Callable[[dict[str, Any], T], T], float]] = []
        self._pairing: Callable[[dict[str, Any], list[T]], list[list[T]]] | None = None
        self._selectors: list[tuple[Callable[[dict[str, Any], list[T]], list[T]], SelectorType]] = []
        self._crossover: Callable[[dict[str, Any], list[T]], list[T]] | None = None
        self._fitness: Callable[[dict[str, Any], T], ComparableNumber] | None = None

    def ready_to_build(self) -> tuple[bool, str]:
        '''
        Returns whether this builder is sufficiently initialized
        so it can be used to build an instance of `GA`
        it also returns a string with a reason on why it can't be built
        '''
        check_pop: tuple[bool, str] = self._check_population()
        check_gen: tuple[bool, str] = self._check_generator()
        check_cross: tuple[bool, str] = self._check_crossover()
        check_fit: tuple[bool, str] = self._check_fitness()
        check_sel: tuple[bool, str] = self._check_selectors()
        check_pairing: tuple[bool, str] = self._check_pairing()
        check_mut: tuple[bool, str] = self._check_mutators()
        check_mut_prob: tuple[bool, str] = self._check_mutation_probability()
        ready: bool = check_pop[0] and check_gen[0] and check_cross[0] and check_fit[0] and check_sel[0] and check_pairing[0] and check_mut[0] and check_mut_prob[0]
        msg: str = f"{check_pop[1]}\n{check_gen[1]}\n{check_cross[1]}\n{check_fit[1]}\n{check_sel[1]}\n{check_pairing[1]}\n{check_mut[1]}\n{check_mut_prob[1]}\n"
        return (ready, msg)
    
    def build(self) -> GA[T]:
        check_result: tuple[bool, str] = self.ready_to_build();
        if not check_result[0]:
            raise ValueError(f"This instance of GABuilder is not fully initialized\nReason:{check_result[1]}")
        assert self._generator is not None
        assert self._crossover is not None
        assert self._fitness is not None
        assert self._pairing is not None
        gaconfig: GAConfig = GAConfig(
            meta_args=self._meta_args,
            min_population=self._min_population,
            max_population=self._max_population,
            generator=self._generator,
            mutators=self._mutators,
            selectors=self._selectors,
            pairing=self._pairing,
            crossover=self._crossover,
            fitness=self._fitness,
            mutation_probability=self._mutation_probability
        )
        return GA(gaconfig)
    
    # Setters ++++++++++++++++++++++++++++++++++++++++++++++++
    
    def add_meta_arg(self, k: str, v: Any) -> 'GABuilder[T]':
        '''
        Adds a meta-argument to this builder
        arguments:
        k: the key or name of the argument
        v: the associated value
        returns this instance
        '''
        self._meta_args[k] = v
        return self
    
    def set_max_population(self, max_p: int) -> 'GABuilder[T]':
        '''
        Defines the maximum size of the `GA`'s population
        arguments:
        max_p: the maximum size of the population
        if `max_p` is less than the current minimum population size value, the
        minimum population size value will also be set to `max_p`
        returns this instance
        '''
        if max_p <= 0:
            raise ValueError(f"Maximum population must be strictly greater than 0 {max_p}")
        self._max_population = max_p
        if max_p < self._min_population:
            self._min_population = max_p
        return self

    def set_min_population(self, min_p: int) -> 'GABuilder[T]':
        '''
        Defines the minimum size of the `GA`'s population
        arguments:
        min_p: the minimum size of the population
        if `min_p` is greater than the current maximum population size value, the
        maximum population size value will also be set to `max_p`
        returns this instance
        '''
        if min_p <= 0:
            raise ValueError(f"Minimum population must be strictly greater than 0 {min_p}")
        self._min_population = min_p
        if min_p > self._max_population:
            self._max_population = min_p
        return self
    
    def set_generator(self, generator: Callable[[dict[str, Any]], T]) -> 'GABuilder[T]':
        '''
        Sets the generator function
        arguments:
        generator: the generator to use, if one is already this, it will be replaced by this one
        returns this instance
        '''
        self._generator = generator
        return self
    
    def set_fitness(self, fitness: Callable[[dict[str, Any], T], ComparableNumber]) -> 'GABuilder[T]':
        '''
        Sets the fitness function
        arguments:
        fitness: the fitness function to use, if one is already set, it will be replaced by this one
        returns this instance
        '''
        self._fitness = fitness
        return self

    def add_selector(self, selector: Callable[[dict[str, Any], list[T]], list[T]], type: SelectorType) -> 'GABuilder[T]':
        '''
        Adds a selector function
        arguments:
        selector: the selector function
        type: indicates the type of selector, used for crossover, elitism, or culling (see `SelectorType`)
        returns this instance
        '''
        self._selectors.append((selector, type))
        return self
    
    def set_pairing(self, pairing: Callable[[dict[str, Any], list[T]], list[list[T]]]):
        '''
        Sets the pairing function
        arguments: the pairing function to use, if one is already set, it will be replaced by this one
        returns this instance
        '''
        self._pairing = pairing
        return self
    
    def add_mutator(self, mutator: Callable[[dict[str, Any], T], T], pweight: float) -> 'GABuilder[T]':
        '''
        Adds a mutator function
        arguments:
        mutator: the mutator function
        pweight: the probability weight that this specific mutator will be used, this
                     is independent of the mutation probability for the `GA` algorithm
        returns this instance
        '''
        if pweight <= 0 :
            raise ValueError(f"probability weight must be a value greater than 0 {pweight}")
        self._mutators.append((mutator, pweight))
        return self

    def set_crossover(self, crossover: Callable[[dict[str, Any], list[T]], list[T]]) -> 'GABuilder[T]':
        '''
        Sets the crossover function
        arguments:
        crossover: the crossover function to use, if one is already this, it will be replaced by this one
        returns this instance
        '''
        self._crossover = crossover
        return self
    
    def set_mutation_probability(self, mp: float) -> 'GABuilder[T]':
        '''
        Sets the probability of running the mutation process on a child
        arguments:
        mp: the probability of running the mutation process on a child
        returns this instance
        '''
        if mp <= 0 or mp > 1:
            raise ValueError(f"Invalid mutation probability {mp}")
        self._mutation_probability = mp
        return self

    # Setters ------------------------------------------------

    # Getters ++++++++++++++++++++++++++++++++++++++++++++++++

    def get_meta_args(self) -> dict[str, Any]:
        '''
        Returns the meta arguments set for this builder
        '''
        return self._meta_args
    
    def get_min_population(self) -> int:
        '''
        Returns the minimum population size for this builder
        '''
        return self._min_population
    
    def get_max_population(self) -> int:
        '''
        Returns the maximum population size for this builder
        '''
        return self._max_population
    
    def get_generator(self) -> Callable[[dict[str, Any]], T] | None:
        '''
        Returns the generator function for this builder, or `None` if one has not been set 
        '''
        return self._generator
    
    def get_fitness(self) -> Callable[[dict[str, Any], T], ComparableNumber] | None:
        '''
        Returns the fitness function for this builder, or `None` if one has not been set
        '''
        return self._fitness
    
    def get_crossover(self) -> Callable[[dict[str, Any], list[T]], list[T]] | None:
        '''
        Returns the crossover function for this builder, or `None` of one has not been set
        '''
        return self._crossover
    
    def get_mutators(self) -> list[tuple[Callable[[dict[str, Any], T], T], float]]:
        '''
        Returns the list of mutators for this builder, each mutator has:
        1. The mutator function
        2. A probability weight for that mutator to be used, this is independent of the probability
           of mutation of the `GA` instance
        '''
        return self._mutators
    
    def get_selectors(self) -> list[tuple[Callable[[dict[str, Any], list[T]], list[T]], SelectorType]]:
        '''
        Returns the list of selectors for this builder, each selector has:
        1. The selector function
        2. A selector type (see `SelectorType`)
        '''
        return self._selectors
    
    def get_pairing(self) -> Callable[[dict[str, Any], list[T]], list[list[T]]] | None:
        '''
        Returns the pairing function for this builder, or `None` of one has not been set
        '''
        return self._pairing
    
    def get_mutation_probability(self) -> float:
        '''
        Returns the mutation probability for this builder
        '''
        return self._mutation_probability

    # Getters ------------------------------------------------

    # Checkers +++++++++++++++++++++++++++++++++++++++++++++++

    def _check_population(self) -> tuple[bool, str]:
        if self._max_population <= 0 or self._min_population <= 0:
            return (False, f"Populations not fully set (min: {self._min_population}, max: {self._max_population})")
        else:
            return (True, "Populations OK")
        
    def _check_fitness(self) -> tuple[bool, str]:
        if self._fitness is None:
            return (False, "Fitness function not set")
        else:
            return (True, "Fitness OK")
        
    def _check_generator(self) -> tuple[bool, str]:
        if self._generator is None:
            return (False, "Generator function not set")
        else:
            return (True, "Generator OK")
        
    def _check_crossover(self) -> tuple[bool, str]:
        if self._crossover is None:
            return (False, "Crossover function not set")
        else:
            return (True, "Crossover OK")
        
    def _check_selectors(self) -> tuple[bool, str]:
        if len(self._selectors) == 0:
            return (False, "No selector set")
        else:
            selector_types: list[SelectorType] = [t for (s, t) in self._selectors]
            if SelectorType.CULLING in selector_types:
                if not SelectorType.PAIRING in selector_types and not SelectorType.ELITISM in selector_types:
                    return (False, f"{SelectorType.CULLING.name} selector with neither a {SelectorType.PAIRING.name} or a {SelectorType.CULLING.name}")
            return (True, "Selectors OK")
        
    def _check_pairing(self) -> tuple[bool, str]:
        if self._pairing is None:
            return (False, "Pairing function not set")
        return (True, "Pairing OK")
            
    def _check_mutators(self) -> tuple[bool, str]:
        if len(self._mutators) == 0:
            return (False, "No mutator set")
        else:
            return (True, "Mutators OK")
            
    def _check_mutation_probability(self) -> tuple[bool, str]:
        if self._mutation_probability < 0 or self._mutation_probability > 1:
            return (False, f"Invalid mutation probability {self._mutation_probability}")
        elif self._mutation_probability == 0:
            return (True, "Warning: Mutation Probability is 0")
        else:
            return (True, "Mutation Probability OK")

    # Checkers -----------------------------------------------

    # Overwritten functions +++++++++++++++++++++++++++++++++++

    def __repr__(self) -> str:
        meta_args: str = "Meta-args:" + "\n".join(map(lambda ma: f"{ma[0]} -> {ma[1]!r}", self._meta_args.items()))
        min_pop: str = f"Min population size: {self._min_population}"
        max_pop: str = f"Max population size: {self._max_population}"
        gen: str = f"Generator: {'None' if self._generator is None else self._generator.__name__}"
        fit: str = f"Fitness: {'None' if self._fitness is None else self._fitness.__name__}"
        cross: str = f"Crossover: {'None' if self._crossover is None else self._crossover.__name__}"
        muts: str = f"Mutators: " + "\n".join(map(lambda mp: f"{mp[0].__name__} (p = {mp[1]})", self._mutators))
        sel: str = f"Selectors: " + "\n".join(map(lambda spt: f"{spt[0].__name__} (priority = {spt[1]}) (type = {spt[1].name})", self._selectors))
        mut_prob: str = f"Mutation probability: {self._mutation_probability}"
        return f"GABuilder(\n{meta_args}\n{min_pop}\n{max_pop}\n{gen}\n{fit}\n{cross}\n{muts}\n{sel}\n{mut_prob}\n)"

    # Overwritten functions -----------------------------------
    
