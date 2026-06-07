from search_api.graph_search.graphs import WeightedGraph
from typing import Any
from search_api.graph_search.shortest_path.min_heap import MinHeap
from dataclasses import dataclass

@dataclass
class DijkstraInfo:
    '''
    A simple struct-like class to model the
    information used for the generated "function"
    by Dijkstra's algorithm
    '''
    cost: int # The minimum cost to a given vertex from a starting vertex s
    parent: int | None # How to reach a vertex following the minimum cost path

import sys
INF: int = sys.maxsize

def _get_weight_helper(g: WeightedGraph[Any], a: int, b: int) -> int:
    '''
    Helper function to get the weight of a vertex between two vertices
    in a specific graph
    This function will raise an exception if either
    1. Any vertex is invalid.
    2. The edge (a, b), or (b, a) if `g` is undirected, does not exist
    '''
    weight: int | None = g.get_weight_for_edge(a, b)
    if weight is None:
        raise ValueError(f"Invalid/Non-existent edge ({a}, {b}) exists in the graph")
    return weight

def dijkstra(g: WeightedGraph[Any], s: int) -> dict[int, DijkstraInfo]:
    '''
    Dijkstra's algorithm generates a function `D_s` where `s` is the starting vertex
    and `D_s(v)`, where `v` is a vertex, is a function that will return a pair (distance, parent)
    where `distance` 
    
    is the minimum cost to go from `s` to `v` and `parent` is a vertex `u`
    that will be used to get to `v` following the minimum cost path starting from `s`.
    '''
    unvisited: set[int] = g.vertices_ids()
    d: dict[int, DijkstraInfo] = {}
    for v in unvisited:
        d[v] = DijkstraInfo(INF, None)
    d[s].cost = 0

    # Initialization of the min heap with it's associate compare function
    def compare(a: tuple[int, int], b: tuple[int, int]) -> int:
        return a[1] - b[1]
    min_heap: MinHeap[tuple[int, int]] = MinHeap(compare)
    min_heap.insert((s, d[s].cost))

    while len(unvisited) > 0:
        v = min_heap.extract_min()[0] # we only care about the vertex's id
        is_stale: bool = v not in unvisited
        # We check if the value extracted correspond to an old value
        # This is because we are inserting a new value to the heap
        # whenever we update it's value.
        if not is_stale:
            unvisited.remove(v) # remove v from unvisited to make sure we finish
            for w in g.neighbors(v):
                cost_v_w: int = _get_weight_helper(g, v, w)
                if d[w].cost > d[v].cost + cost_v_w:
                    d[w].cost = d[v].cost + cost_v_w
                    d[w].parent = v
                    min_heap.insert((w, d[w].cost))
    return d

#TODO: Answer/complete the following questions/tasks:
# 1. Why the function uses Any as the generic type for Graph?
# 2. What is the reason to hint the use of MinHeap?
# 3. We are now only importing WeightedUndirectedGraph so you have an implementation to test function dijkstra, would the algorithm also work for a directed implementation?
# 4. Would the algorithm work if instead of a WeightedUndirectedGraph we used Graph as the argument?
# 5. Could the graph taken have negative weights?
# 6. Test the function `dijkstra` on a `WeightedUndirectedGraph`
# 7. In the min_heap, why we only insert the starting vertex and not all of them at the beginning?

if __name__ == "__main__":
    from search_api.graph_search.weighted_undirected_graph import WeightedUndirectedGraph
    from search_api.graph_search.graphs import Vertex
    g: WeightedUndirectedGraph[Any] = WeightedUndirectedGraph()
    g.add_vertex(Vertex[str](1, "A"))
    g.add_vertex(Vertex[str](2, "B"))
    g.add_vertex(Vertex[str](3, "C"))
    g.add_vertex(Vertex[str](4, "D"))
    g.add_vertex(Vertex[str](5, "E"))
    g.add_weighted_edge(1, 2, 5)
    g.add_weighted_edge(1, 3, 10)
    g.add_weighted_edge(2, 3, 3)
    g.add_weighted_edge(3, 4, 5)
    g.add_weighted_edge(3, 5, 12)
    g.add_weighted_edge(4, 5, 5)
    print(f"Calculating Dijkstra for graph\n{g}")
    d_a: dict[int, DijkstraInfo] = dijkstra(g, 1)
    print("Calculated d function starting from A:\n")
    for v in sorted(d_a):
        di = d_a[v]
        print(f"{v} -> (cost: {di.cost}, parent: {di.parent})")

# Additional tasks:
# 1. For every vertex show the shortest path from A to that vertex
# 2. Instead of ID's show the name of the vertex (the value at info)
