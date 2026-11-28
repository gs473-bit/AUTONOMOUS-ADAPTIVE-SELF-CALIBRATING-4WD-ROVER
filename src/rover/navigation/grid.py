"""Shortest paths on a metric occupancy grid, with known-free footprint clearance."""

from dataclasses import dataclass
from heapq import heappop, heappush
import math

Cell = tuple[int, int]
Point = tuple[float, float]
_STEPS = ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))


@dataclass(frozen=True)
class Grid:
    width: int
    height: int
    resolution: float
    origin: Point
    occupancy: tuple[int, ...]

    def __post_init__(self):
        if self.width < 1 or self.height < 1 or len(self.occupancy) != self.width * self.height:
            raise ValueError("Invalid occupancy grid dimensions")
        if not math.isfinite(self.resolution) or self.resolution <= 0:
            raise ValueError("Grid resolution must be finite and positive")
        if len(self.origin) != 2 or not all(map(math.isfinite, self.origin)):
            raise ValueError("Grid origin must be a finite point")

    def cell(self, point: Point) -> Cell:
        x, y = point
        ox, oy = self.origin
        return math.floor((x - ox) / self.resolution), math.floor((y - oy) / self.resolution)

    def center(self, cell: Cell) -> Point:
        return tuple(o + (c + 0.5) * self.resolution for c, o in zip(cell, self.origin))

    def free(self, cell: Cell) -> bool:
        x, y = cell
        return (0 <= x < self.width and 0 <= y < self.height
                and self.occupancy[y * self.width + x] == 0)


def _clearance_offsets(radius_cells: float):
    reach = math.floor(radius_cells + 1)
    return [(x, y) for x in range(-reach, reach + 1) for y in range(-reach, reach + 1)
            if math.hypot(max(abs(x) - 1, 0), max(abs(y) - 1, 0)) <= radius_cells]


def _route_network(routes, grid):
    """Rasterize configured corridors, including both flank cells at a corner."""
    network = set()
    for route in routes:
        cells = [grid.cell(p) for p in route]
        if any(not (0 <= x < grid.width and 0 <= y < grid.height) for x, y in cells):
            raise ValueError("A candidate path leaves the map in corridors-only mode")
        network.update(cells)
        for a, b in zip(cells, cells[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            count = max(abs(dx), abs(dy))
            prev = a
            for i in range(1, count + 1):
                cur = (a[0] + round(dx * i / count), a[1] + round(dy * i / count))
                network.update((cur, (prev[0], cur[1]), (cur[0], prev[1])))
                prev = cur
    return network


def shortest_path(grid: Grid, start: Point, goal: Point, *, clearance_m: float,
                  routes=(), allow_shortcuts: bool = True) -> list[Point]:
    """Route from the current pose. Empty means no known-free route.

    Without shortcuts, the union of supplied routes is the traversable network.
    With shortcuts, any known-free cell can be used. The returned route is
    shortest on the eight-connected grid, with no diagonal corner cutting.
    """
    if not math.isfinite(clearance_m) or clearance_m < 0:
        raise ValueError("Footprint clearance must be finite and non-negative")
    first, last = grid.cell(start), grid.cell(goal)
    network = None if allow_shortcuts else _route_network(routes, grid)
    offsets = _clearance_offsets(clearance_m / grid.resolution) if clearance_m else [(0, 0)]
    free_cache = {}

    def clear(cell):
        if cell not in free_cache:
            x, y = cell
            free_cache[cell] = (network is None or cell in network) and all(
                grid.free((x + dx, y + dy)) for dx, dy in offsets
            )
        return free_cache[cell]

    if not clear(first) or not clear(last):
        return []
    if first == last:
        return [start, goal]

    queue = [(math.dist(first, last), 0.0, first)]
    costs = {first: 0.0}
    parent = {}
    while queue:
        _, cost, current = heappop(queue)
        if cost != costs[current]:
            continue
        if current == last:
            cells = [last]
            while cells[-1] != first:
                cells.append(parent[cells[-1]])
            # Enter and leave via the cell centers. This also avoids a direct
            # segment from an arbitrary pose cutting across a neighboring cell.
            return [start, *(grid.center(c) for c in reversed(cells)), goal]
        x, y = current
        for dx, dy in _STEPS:
            neighbor = (x + dx, y + dy)
            if not clear(neighbor):
                continue
            if dx and dy and not (clear((x + dx, y)) and clear((x, y + dy))):
                continue
            candidate = cost + math.hypot(dx, dy)
            if candidate < costs.get(neighbor, math.inf):
                costs[neighbor] = candidate
                parent[neighbor] = current
                heappush(queue, (candidate + math.dist(neighbor, last), candidate, neighbor))
    return []
