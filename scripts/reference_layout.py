from collections import deque
from dataclasses import dataclass

Cell = tuple[int, int]


@dataclass(frozen=True)
class Paths:
    seats: int
    entrance_nodes: int
    pickup_nodes: int


def neighbors(cell: Cell):
    x, y = cell
    return ((x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y))


def distances(walk: set[Cell], starts: list[Cell]) -> dict[Cell, int]:
    nodes = dict.fromkeys(starts, 1)
    queue = deque(starts)
    while queue:
        cell = queue.popleft()
        for neighbor in neighbors(cell):
            if neighbor in walk and neighbor not in nodes:
                nodes[neighbor] = nodes[cell] + 1
                queue.append(neighbor)
    return nodes


def terminal_nodes(nodes: dict[Cell, int], furniture: Cell) -> int | None:
    return min(
        (nodes[cell] + 1 for cell in neighbors(furniture) if cell in nodes),
        default=None,
    )


def open_aisle(width: int, height: int) -> list[tuple[Cell, Cell]]:
    middle = width // 2
    outer = min(middle + 5, width - 3)
    columns = (
        [(2, 1), (width - 3, width - 2)]
        if width < 13
        else [(middle - 3, middle - 4), (middle + 1, middle), (outer, outer + 1)]
    )
    rows = range(max(1, height // 2 - 3), min(height - 2, height // 2 + 7))
    return [((chair, y), (table, y)) for chair, table in columns for y in rows]


def paths(width: int, height: int, counter_height: int, decorated: bool) -> Paths:
    pairs = open_aisle(width, height)
    occupied = {cell for pair in pairs for cell in pair}
    if decorated:
        occupied.update((15, y) for y in range(4, 15))
    walk = {(x, y) for x in range(width) for y in range(height)} - occupied
    pickups = [(width - 1, y) for y in range(min(counter_height, height))]
    from_entrance = distances(walk, [(1, 0)])
    from_pickup = distances(walk, pickups)
    reachable = []
    for chair, table in pairs:
        entrance = terminal_nodes(from_entrance, chair)
        pickup = terminal_nodes(from_pickup, table) or terminal_nodes(
            from_pickup, chair
        )
        if entrance is not None and pickup is not None:
            reachable.append((entrance, pickup))
    return Paths(
        len(reachable),
        max(entrance for entrance, _ in reachable),
        max(pickup for _, pickup in reachable),
    )
