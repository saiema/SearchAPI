from search_api.graph_search.graphs import Graph, Vertex, T

class VisitedControl():
    '''
    Represents information to hold a visited status (True/False)
    By default the visited status is False
    '''

    def __init__(self):
        # Initializes the visited status to False
        self._visited = False

    @property
    def visited(self) -> bool:
        '''
        Returns the visited status of this object
        '''
        return self._visited
    
    @visited.setter
    def visited(self, v: bool) -> None:
        '''
        Sets the visited status of this object
        '''
        self._visited = v

    def __eq__(self, other) -> bool:
        '''
        This is the same as other, iff other is an
        instance of VisitedControl, and the visited status
        is the same as this object
        '''
        if other is None:
            return False
        if not isinstance(other, VisitedControl):
            return False
        return self._visited == other._visited
    
    def __repr__(self) -> str:
        return f"VisitedControl(visited={self._visited})"
    
    def __str__(self) -> str:
        if self._visited:
            return "Visited"
        return "Unvisited"
    
class VisitedTimeAndColorControl():
    '''
    Represents information to hold the following information:
    1. A visited status (True/False)
    2. A seen timestamp (when was this vertex first discovered)
    3. A finished timestamp (when was this vertex fully evaluated)
    4. A color:
        a. White (0) for when this vertex was not yet discovered
        b. Gray (1) for then this vertex was discovered
        c. Black (2) for when this vertex was fully evaluated
    By default the information will be:
        visited: False
        seen and finished: None (undefined)
        color: White (0)
    '''

    # Three constants for the default colors

    WHITE = 0
    GRAY = 1
    BLACK = 2

    # Mapping between default colors and their representation/meaning

    COLOR_INFO = {
        WHITE: "White (undiscovered)",
        GRAY: "Gray (discovered but not finished)",
        BLACK: "Black (finished)"
    }

    @classmethod
    def color_info(cls, c: int) -> str:
        return cls.COLOR_INFO.get(c, f"{c} (finished)")

    def __init__(self):
        # Initializes the visited status to False
        self._visited = False
        self._seen = None
        self._finished = None
        self._color = VisitedTimeAndColorControl.WHITE

    @property
    def visited(self) -> bool:
        '''
        Returns the visited status of this object
        '''
        return self._visited
    
    @visited.setter
    def visited(self, v: bool) -> None:
        '''
        Sets the visited status of this object
        '''
        self._visited = v

    @property
    def seen(self) -> int | None:
        return self._seen
    
    @seen.setter
    def seen(self, t: int) -> None:
        self._seen = t

    @property
    def finished(self) -> int | None:
        return self._finished
    
    @finished.setter
    def finished(self, t: int) -> None:
        self._finished = t

    @property
    def color(self) -> int:
        return self._color
    
    @color.setter
    def color(self, c: int) -> None:
        self._color = c

    def __eq__(self, other) -> bool:
        '''
        This is the same as other, iff other is an
        instance of VisitedTimeAndColorControl, and
        all properties are the same as this object
        '''
        if other is None:
            return False
        if not isinstance(other, VisitedTimeAndColorControl):
            return False
        if self.visited != other.visited:
            return False
        if self.seen != other.seen:
            return False
        if self.finished != other.finished:
            return False
        return self.color == other.color
    
    def __repr__(self) -> str:
        v: str = f"visited={self._visited}"
        s: str = f"seen={self._seen}"
        f: str = f"finished={self._finished}"
        c: str = f"color={self._color}"
        return f"VisitedTimeAndColorControl({v}, {s}, {f}, {c})"
    
    def __str__(self) -> str:
        v: str = "Visited" if self._visited else "Unvisited"
        s: str = "Seen: " + ("Undefined" if self._seen is None else str(self._seen))
        f: str = "Finished: " + ("Undefined" if self._finished is None else str(self._finished))
        c: str = f"Color {VisitedTimeAndColorControl.color_info(self._color)}"
        return f"{v}, {s}, {f}, {c}"

def dfs_visited_control(g: Graph[VisitedControl]) -> None:
    '''
    For every unvisited vertex in `g`, run dfs with visited control
    '''
    for v in g.vertices_ids():
        vv: Vertex[VisitedControl] | None = _helper_get_vertex(g, v)
        if not vv.info.visited:
            dfs_visited_control_from(g, v)
            print(f"From {v} we got\n{g!r}") # only for debugging purposes

def dfs_visited_control_from(g: Graph[VisitedControl], v: int) -> None:
    '''
    Given a graph, and a starting vertex `v` a vertex of `g`
    run depth first search, marking every visited vertex
    '''
    if v not in g.vertices_ids():
        raise ValueError(f"{v} is not a vertex of graph g")
    stack: list[int] = []
    stack.append(v)
    while len(stack) > 0:
        c = stack.pop()
        cv: Vertex[VisitedControl] = _helper_get_vertex(g, c)
        if not cv.info.visited:
            cv.info.visited = True
            for n in g.neighbors(c):
                nv: Vertex[VisitedControl] = _helper_get_vertex(g, n)
                if not nv.info.visited:
                    stack.append(n)

class Timer():
    '''
    A simple timer class to get timestamps on the DFS algorithm
    Each timer will start at time zero
    '''

    def __init__(self):
        self._time = 0

    def tick(self) -> None:
        '''
        Increase the timer by 1
        '''
        self._time += 1

    def get_time(self) -> int:
        '''
        Returns the current time without modifying the timer's state
        '''
        return self._time
    
    def __repr__(self) -> str:
        return f"Timer(time={self._time})"
    
    def __str__(self) -> str:
        return f"Timer({self._time})"

def _helper_get_vertex(g: Graph[T], v: int) -> Vertex[T]:
    '''
    Helper function to get a vertex associated with a vertex's id
    in a specific graph
    This function will raise an exception if the vertex is not a
    valid id
    '''
    vertex = g.get_vertex(v)
    if vertex is None:
        raise ValueError(f"no vertex with id ({v}) exists in the graph")
    return vertex


def dfs_vtc_control(g: Graph[VisitedTimeAndColorControl]) -> None:
    '''
    For every unvisited vertex in `g`, run dfs with vtc control
    '''
    timer = Timer()
    for v in g.vertices_ids():
        vv: Vertex[VisitedTimeAndColorControl] = _helper_get_vertex(g, v)
        assert vv is not None
        v_as_vertex: Vertex[VisitedTimeAndColorControl] = vv
        if v_as_vertex.info.color == VisitedTimeAndColorControl.WHITE:
            dfs_vtc_control_from(g, v, timer, v)
            print(f"From {v} we got\n{g!r}") # only for debugging purposes

def dfs_vtc_control_from(g: Graph[VisitedTimeAndColorControl], v: int, timer: Timer, c: int = VisitedTimeAndColorControl.BLACK) -> None:
    '''
    Given a graph `g`, a starting vertex `v` a vertex of `g`, a `timer`, and a
    finished color `c`
    run depth first search, marking every visited vertex with timestamps and color `c`
    '''
    vv: Vertex[VisitedTimeAndColorControl]  = _helper_get_vertex(g, v)
    if vv.info.color != VisitedTimeAndColorControl.WHITE:
        return
    timer.tick()
    vv.info.seen = timer.get_time()
    vv.info.color = VisitedTimeAndColorControl.GRAY
    vv.info.visited = True
    for n in g.neighbors(v):
        dfs_vtc_control_from(g, n, timer, c)
    timer.tick()
    vv.info.color = c
    vv.info.finished = timer.get_time()

def test_visited():
    from undirected_graph import UndirectedGraph
    g: UndirectedGraph[VisitedControl] = UndirectedGraph()
    for i in range(1, 10):
        g.add_vertex(Vertex(i, VisitedControl()))
    g.add_edge(1, 4)
    g.add_edge(1, 5)
    g.add_edge(2, 5)
    g.add_edge(4, 5)
    g.add_edge(4, 6)
    g.add_edge(6, 7)
    g.add_edge(7, 8)
    g.add_edge(6, 9)
    g.add_edge(8, 9)
    print(f"My graph is:\n{g!r}")
    print("Running DFS ...")
    dfs_visited_control(g)

def test_vtc():
    from undirected_graph import UndirectedGraph
    g: UndirectedGraph[VisitedTimeAndColorControl] = UndirectedGraph()
    for i in range(1, 10):
        g.add_vertex(Vertex(i, VisitedTimeAndColorControl()))
    g.add_edge(1, 4)
    g.add_edge(4, 6)
    g.add_edge(4, 7)
    g.add_edge(6, 7)
    g.add_edge(6, 9)
    g.add_edge(7, 8)
    g.add_edge(8, 9)

    g.add_edge(2, 5)
    g.add_edge(5, 3)
    print(f"My graph is:\n{g!r}")
    print("Running DFS with visited, time, and color control ...")
    dfs_vtc_control(g)   

if __name__ == "__main__":
    test_vtc()
