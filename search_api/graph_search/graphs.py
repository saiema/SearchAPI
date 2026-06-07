'''
Core abstractions for graph data structures:
- Vertex[T]: a vertex with an immutable id and mutable info
- Graph[T]: an abstract class representing graphs

Graph implementations must be implemented on separate files
you will need to import Vertex, Graph, and T from this module
'''

from typing import Generic, TypeVar
from abc import ABC, abstractmethod

T = TypeVar("T")

class Vertex(Generic[T]):
    '''
    Vertex class
    A generalization of a Graph's vertex with an
    identifier field (id), and mutable information field (field)
    '''
    def __init__(self, id: int, info: T):
        self._id = id
        self._info = info

    @property
    def id(self) -> int:
        '''
        returns the id of this vertex
        as a property, you can access id as
        it were a field.
        '''
        return self._id

    @property
    def info(self) -> T:
        '''
        returns the info of this vertex
        as a property, you can access info as
        it were a field.
        '''
        return self._info

    @info.setter
    def info(self, value: T) -> None:
        '''
        allows to change the information of this vertex,
        as a setter, you can set the value for this field
        as if you were dealing with a field.
        '''
        self._info = value

    def __hash__(self) -> int:
        '''
        Returns the hash, unique identifier for this vertex
        '''
        return hash(self._id)

    def __eq__(self, other) -> bool:
        '''
        Returns whether other is a Vertex and has
        the same id as this vertex
        '''
        if not isinstance(other, Vertex):
            return False
        if self._id != other._id:
            return False
        return True

    def __repr__(self) -> str:
        '''
        Returns a debug-like string representation
        '''
        return f"Vertex(id={self._id}, info={self._info!r})"


class Graph(Generic[T], ABC):
    '''
    An abstract Graph class, it works on generic
    vertices. 
    '''

    @abstractmethod
    def is_directed(self) -> bool:
        '''
        Returns whether this graph is directed (True) or undirected (False)
        '''
        raise NotImplementedError

    @abstractmethod
    def add_vertex(self, v: Vertex[T]) -> bool:
        '''
        Adds a new vertex `v` to this graph.
        it returns `True` iff there is not another vertex
        `w` such that `w.id == v.id`
        '''
        raise NotImplementedError

    @abstractmethod
    def add_edge_vertices(self, a: Vertex[T], b: Vertex[T], add_on_missing: bool = False) -> bool:
        '''
        Adds an edge between vertices `a` and `b`
        Returns `True` if there is not already an edge between
        `a` and `b` (direction will only matter for Directed Graphs)
        If either `a` or `b` do not exist as vertices, this function will either:
        - return `False` if `add_on_missing` is `False`
        - add the missing vertices and return `True` if `add_on_missing` is `True`
        '''
        raise NotImplementedError
    
    @abstractmethod
    def add_edge(self, a: int, b: int) -> bool:
        '''
        Adds an edge between two existing vertices `a` and `b`
        returns `True` iff there is no existing edge
        '''
        raise NotImplementedError

    @abstractmethod
    def vertices(self) -> list[Vertex[T]]:
        '''
        Returns the list of vertices on this graph
        '''
        raise NotImplementedError
    
    @abstractmethod
    def vertices_ids(self) -> set[int]:
        '''
        Returns the set of vertices ids on this graph
        '''
        raise NotImplementedError
    
    @abstractmethod
    def get_vertex(self, id: int) -> Vertex[T] | None:
        '''
        Given an `id`, returns the vertex with the corresponding id
        or return `None` if this graph does not contains any vertex `v`
        such that `v.id == id`
        '''
        raise NotImplementedError

    @abstractmethod
    def edges(self) -> set[tuple[int, int]]:
        '''
        Return a set with the edges in this graph
        '''
        raise NotImplementedError
    
    @abstractmethod
    def neighbors(self, id: int) -> set[int]:
        '''
        Returns a set of neighbors for a vertex with id `id`
        '''
        raise NotImplementedError
    
    def _edges_repr(self) -> str:
        # Helper function to get edges representation
        edges_rep = "Edges:\n"
        arrow_to_use = "-->" if self.is_directed() else "<-->"
        for (a, b) in self.edges():
            edges_rep += f"({a} {arrow_to_use} {b})\n"
        return edges_rep
    
    def __repr__(self) -> str:
        vertices_str = f"Vertices: {self.vertices_ids()}\n"
        vertices_info = "Vertices information:\n"
        for v in self.vertices():
            vertices_info += f"{v!r}\n"
        return vertices_str + vertices_info + self._edges_repr()
    

class WeightedGraph(Graph[T], ABC):
    '''
    An abstract weighted graph
    '''

    @abstractmethod
    def add_edge_vertices(self, a: Vertex[T], b: Vertex[T], add_on_missing: bool = False) -> bool:
        '''
        Adds an edge between vertices `a` and `b` with a weight of zero
        Returns `True` if there is not already an edge between
        `a` and `b` (direction will only matter for Directed Graphs)
        If either `a` or `b` do not exist as vertices, this function will either:
        - return `False` if `add_on_missing` is `False`
        - add the missing vertices and return `True` if `add_on_missing` is `True`
        '''
        raise NotImplementedError

    @abstractmethod
    def add_edge(self, a: int, b: int) -> bool:
        '''
        Adds an edge between two existing vertices `a` and `b` with a weight of zero
        returns `True` iff there is no existing edge
        '''
        raise NotImplementedError

    @abstractmethod
    def add_weighted_edge(self, a: int, b: int, w: int) -> bool:
        '''
        Adds an edge between two existing vertices `a` and `b` with weight `w`
        returns `True` iff there is no existing edge
        '''
        raise NotImplementedError
    
    @abstractmethod
    def set_weight_for_edge(self, a: int, b: int, w: int) -> bool:
        '''
        Sets the weight for edge `(a, b)` to `w`
        Returns `True` iff the edge `(a, b)` exists in this graph
        '''
        raise NotImplementedError
    
    @abstractmethod
    def get_weight_for_edge(self, a: int, b: int) -> int | None:
        '''
        Returns the weight for edge `(a, b)` or `None` if there is no such edge
        '''
        raise NotImplementedError
    
    @abstractmethod
    def ordered_neighbors(self, id: int, ascending: bool = True) -> list[int]:
        '''
        return an ordered list of neighbors of vertex with id `id`
        The order is in ascending order if `ascending` is `True`,
        or descending order if `ascending` is `False`.
        By default `ascending` is `True` 
        '''
        raise NotImplementedError
    
    @abstractmethod
    def ordered_edges(self, ascending: bool = True) -> list[tuple[int, int, int]]:
        '''
        returns all edges in this graph with their corresponding weights
        The order is in ascending order if `ascending` is `True`,
        or descending order if `ascending` is `False`.
        By default `ascending` is `True`
        '''
        raise NotImplementedError
    
    def _edges_repr(self) -> str:
        # Helper function to get edges representation
        edges_rep = "Edges:\n"
        for (a, b, w) in self.ordered_edges():
            arrow = f"-- {w} -->" if self.is_directed() else f"<-- {w} -->"
            edges_rep += f"({a} {arrow} {b})\n"
        return edges_rep