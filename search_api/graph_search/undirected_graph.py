from search_api.graph_search.graphs import Graph, Vertex, T


class UndirectedGraph(Graph[T]):
    '''
    An undirected graph implementation of the `Graph` interface.
    '''

    def __init__(self):
        # Internal representation:
        # - _vertices stores all vertices in this graph
        # - _edges stores all undirected edges as sorted (u, v) tuples
        #          the sorted nature allows for more efficient lookups
        # - _adj maps each vertex ID to the set of its neighbors' ID
        #
        # This introduces some redundancy (the adjacency can be derived
        # from the edge set, and vice versa), but keeping both structures
        # makes common operations faster and the implementation easier to follow.
        self._vertices: dict[int, Vertex[T]] = {}
        self._edges: set[tuple[int, int]] = set()
        self._adj: dict[int, set[int]] = {}

    def is_directed(self) -> bool:
        return False

    # ----------------------------
    # Vertex operations
    # ----------------------------
    def add_vertex(self, v: Vertex[T]) -> bool:
        if v.id in self._vertices:
            return False
        self._vertices[v.id] = v
        self._adj[v.id] = set()
        return True

    def get_vertex(self, id: int) -> Vertex[T] | None:
        # The `get` method for dictionaries accepts a default value to return
        # if the key we provide does not exist. We use `None` as the default
        # to comply with this method's responsibility.
        return self._vertices.get(id, None)

    def vertices(self) -> list[Vertex[T]]:
        return list(self._vertices.values())

    def vertices_ids(self) -> set[int]:
        return set(self._vertices.keys())

    # ----------------------------
    # Edge operations
    # ----------------------------
    
    # Internal helper
    def _check_and_add(self, v: Vertex[T], add_on_missing: bool = False) -> bool:
        # Helper function used by `add_edge_vertices` to ensure that the
        # given vertex is present in the graph. If it is missing and
        # `add_on_missing` is False, we return False; otherwise we add it.
        if v.id not in self._vertices:
            if not add_on_missing:
                return False
            self.add_vertex(v)
        return True

    def add_edge(self, a: int, b: int) -> bool:
        if a not in self._vertices or b not in self._vertices:
            return False

        # We order the edge elements in ascending order
        # This is done for the following reasons:
        # 1. To have a canonical representation for edges
        # 2. To avoid duplicating the edge as `(a, b)` and `(b, a)`
        # 3. It improves the performance on edge lookup (search)
        u, v = (a, b) if a <= b else (b, a)

        if (u, v) in self._edges:
            return False

        self._edges.add((u, v))
        self._adj[u].add(v)
        self._adj[v].add(u)
        return True

    def add_edge_vertices(self, a: Vertex[T], b: Vertex[T], add_on_missing: bool = False) -> bool:
        if not self._check_and_add(a, add_on_missing):
            return False

        if not self._check_and_add(b, add_on_missing):
            return False

        return self.add_edge(a.id, b.id)

    def edges(self) -> set[tuple[int, int]]:
        return set(self._edges)

    def neighbors(self, id: int) -> set[int]:
        if id not in self._adj:
            return set()
        return set(self._adj[id])