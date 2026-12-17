from abc import ABC, abstractmethod
from enum import Enum
from io import StringIO
from typing import Iterator, Union, Generic, TypeVar, Sequence, Tuple, Self, Literal


class Day(ABC):
    @abstractmethod
    def solve_part1(self, input_str: str) -> str:
        raise NotImplemented

    @abstractmethod
    def solve_part2(self, input_str: str) -> str:
        raise NotImplemented


def line_iterator(multiline_string: str, strip_newline: bool = True) -> Iterator[str]:
    for line in StringIO(multiline_string):
        if strip_newline:
            line = line.rstrip('\r\n')
        yield line


# 2D grids

class Direction(Enum):
    Up = (0, -1)
    Down = (0, 1)
    Left = (-1, 0)
    Right = (1, 0)
    UpLeft = (-1, -1)
    UpRight = (1, -1)
    DownLeft = (-1, 1)
    DownRight = (1, 1)

    @property
    def inverse(self) -> Self:
        return DIRECTIONS_INVERSES[self]

    @property
    def only_vertical(self) -> bool:
        return self.value[0] == 0

    @property
    def only_horizontal(self) -> bool:
        return self.value[1] == 0

    @property
    def is_cardinal(self) -> bool:
        return self.only_vertical or self.only_horizontal


DIRECTIONS_ALL = (
    Direction.Up, Direction.UpRight, Direction.Right, Direction.DownRight, Direction.Down, Direction.DownLeft,
    Direction.Left, Direction.UpLeft
)
DIRECTIONS_CARDINAL = (Direction.Up, Direction.Down, Direction.Left, Direction.Right)
DIRECTIONS_ORDINAL = (Direction.UpLeft, Direction.UpRight, Direction.DownLeft, Direction.DownRight)
DIRECTIONS_INVERSES: dict[Direction, Direction] = {d: next(di for di in DIRECTIONS_ALL
                                                           if di.value[0] == 0 - d.value[0]
                                                           and di.value[1] == 0 - d.value[1])
                                                   for d in DIRECTIONS_ALL}
DIRECTION_TURN_CARDINAL = {
    Direction.Up: {'right': Direction.Right, 'left': Direction.Left, 'around': Direction.Down},
    Direction.Right: {'right': Direction.Down, 'left': Direction.Up, 'around': Direction.Left},
    Direction.Down: {'right': Direction.Left, 'left': Direction.Right, 'around': Direction.Up},
    Direction.Left: {'right': Direction.Up, 'left': Direction.Down, 'around': Direction.Right}
}


class Vector:
    __slots__ = ['x', 'y']

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    @staticmethod
    def from_direction(direction: Direction) -> 'Vector':
        return Vector(direction.value[0], direction.value[1])

    def move_in(self, direction: Direction, dist: int = 1) -> Vector:
        return self + Vector(direction.value[0] * dist, direction.value[1] * dist)

    def rotate(self, clockwise_right_angles: int) -> Vector:
        match clockwise_right_angles % 4:
            case 0:
                return Vector(self.x, self.y)
            case 1:
                return Vector(-self.y, self.x)
            case 2:
                return Vector(-self.x, -self.y)
            case 3:
                return Vector(self.y, -self.x)
            case _:
                raise TypeError('clockwise_right_angles must be an int')

    @property
    def manhattan_distance(self) -> int:
        return abs(self.x) + abs(self.y)

    @property
    def area(self):
        return abs(self.x) * abs(self.y)

    def __add__(self, other: Union[Vector, Direction]) -> Vector:
        if isinstance(other, Direction):
            return self.move_in(other)
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Self) -> Vector:
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, multiplier: int) -> Vector:
        return Vector(self.x * multiplier, self.y * multiplier)

    def __repr__(self) -> str:
        return f'Vector({self.x}, {self.y})'

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Vector) and self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))


def json_default_vector(vec: Vector | object):
    if isinstance(vec, Vector):
        return str(vec)
    raise TypeError(f'Cannot serialize {type(vec)} type')


GT = TypeVar('GT')


class AbsGrid(Generic[GT], ABC):
    @property
    @abstractmethod
    def height(self) -> int:
        pass

    @property
    @abstractmethod
    def width(self) -> int:
        pass

    def is_in_bounds(self, pos: Vector) -> bool:
        return 0 <= pos.x < self.width and 0 <= pos.y < self.height

    @abstractmethod
    def get_cell(self, pos: Vector) -> GT:
        pass

    def look_around(self, pos: Vector, directions: Iterator[Direction]) -> Iterator[Tuple[Vector, GT]]:
        for d in directions:
            v = pos + d
            if self.is_in_bounds(v):
                yield v, self.get_cell(v)

    def scan_row(self, y: int) -> Iterator[Tuple[Vector, GT]]:
        for x in range(self.width):
            v = Vector(x, y)
            yield v, self.get_cell(v)

    def scan_column(self, x: int) -> Iterator[Tuple[Vector, GT]]:
        for y in range(self.height):
            v = Vector(x, y)
            yield v, self.get_cell(v)

    def scan_all(self) -> Iterator[Tuple[Vector, GT]]:
        for y in range(self.height):
            for x in range(self.width):
                v = Vector(x, y)
                yield v, self.get_cell(v)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, AbsGrid):
            return False
        if self.width != other.width or self.height != other.height:
            return False
        for v, c in self.scan_all():
            if c != other.get_cell(v):
                return False
        return True


class Grid(AbsGrid[GT]):
    def __init__(self):
        self.lines: list[Sequence[GT]] = []
        self._width: int = 0

    @property
    def height(self):
        return len(self.lines)

    @property
    def width(self):
        return self._width

    def add_line(self, line: Sequence[GT]):
        if len(self.lines) < 1:
            self._width = len(line)
        elif len(line) != self._width:
            raise RuntimeError(f'cannot add line to grid: width mismatch ({len(line)} != {self._width})')
        self.lines.append(line)

    def is_in_bounds(self, pos: Vector) -> bool:
        return 0 <= pos.x < self._width and 0 <= pos.y < len(self.lines)

    def get_cell(self, pos: Vector) -> GT:
        if not self.is_in_bounds(pos):
            raise RuntimeError(f"pos {pos} is out of grid's bounds")
        return self.lines[pos.y][pos.x]


class LGrid(Grid[GT]):
    def __init__(self):
        super().__init__()
        # noinspection PyStatementEffect
        self.lines  # type: list[list[GT]]

    # noinspection method-overriding
    def add_line(self, line: list[GT]):
        if not callable(getattr(line, '__setitem__', None)):
            raise RuntimeError('line must be a list or define a __setitem__() method')
        return super().add_line(line)

    def set_cell(self, pos: Vector, val: GT):
        # Only works if lines are lists or other sequences that allow settings values
        if not self.is_in_bounds(pos):
            raise RuntimeError(f"pos {pos} is out of grid's bounds")
        # noinspection PyUnresolvedReferences
        self.lines[pos.y][pos.x] = val

    def insert_row(self, y: int, row: list[GT]):
        if not 0 <= y <= self.height:
            raise RuntimeError(f'cannot insert row: out of bounds (y={y})')
        if len(row) != self.width:
            raise RuntimeError(f'cannot insert row: width mismatch ({len(row)} != {self.width})')
        self.lines.insert(y, row)

    def insert_column(self, x: int, column: list[GT]):
        if not 0 <= x <= self.width:
            raise RuntimeError(f'cannot insert column: out of bounds (x={x})')
        if len(column) != self.height:
            raise RuntimeError(f'cannot insert column: height mismatch ({len(column)} != {self.height})')
        # noinspection PyTypeChecker
        for i, row in enumerate(self.lines):  # type: int, list[GT]
            row.insert(x, column[i])
        self._width += 1

    def merge_overlay(self, overlay: Grid[GT], mask_vals: GT = None):
        if overlay.width != self.width or overlay.height != self.height:
            raise RuntimeError(f'cannot merge with overlay of different dimensions '
                               f'({overlay.width}x{overlay.height}, expected {self.width}x{self.height})')
        for p, v in overlay.scan_all():
            if v == mask_vals:
                continue
            self.set_cell(p, v)

    @classmethod
    def create(cls, width: int, height: int, fill_item: GT) -> Self:
        grid = cls()
        for y in range(height):
            grid.add_line([fill_item] * width)
        return grid


class LayeredGridLayer:
    def __init__(self, grid: AbsGrid[GT], offset: Vector, transparency_item: GT):
        self.grid = grid
        self.offset = offset
        self._transparency_item = transparency_item

    def get_cell(self, pos: Vector) -> GT:
        np = pos - self.offset
        if self.grid.is_in_bounds(np):
            return self.grid.get_cell(np)
        return self._transparency_item


class LayeredGrid(AbsGrid[GT]):
    def __init__(self, width: int, height: int, transparency_item: GT):
        self._width = width
        self._height = height
        self._transparency_item = transparency_item
        self.layers: list[LayeredGridLayer] = []

    def add_layer(self, grid: AbsGrid[GT], offset: Vector | None = None):
        if offset is None:
            offset = Vector(0, 0)
        self.layers.append(LayeredGridLayer(grid, offset, self._transparency_item))

    @property
    def height(self) -> int:
        return self._height

    @property
    def width(self) -> int:
        return self._width

    def is_in_bounds(self, pos: Vector) -> bool:
        return 0 <= pos.x < self._width and 0 <= pos.y < self._height

    def get_cell(self, pos: Vector) -> GT:
        if not self.is_in_bounds(pos):
            raise RuntimeError(f"pos {pos} is out of grid's bounds")
        for l in reversed(self.layers):
            val = l.get_cell(pos)
            if val != self._transparency_item:
                return val
        return self._transparency_item


class FlippedGrid(AbsGrid[GT]):
    def __init__(self, grid: AbsGrid[GT], along_axis: Literal['x', 'y'] = 'x'):
        self.grid = grid
        self.axis = along_axis

    @property
    def height(self) -> int:
        return self.grid.height

    @property
    def width(self) -> int:
        return self.grid.width

    def get_cell(self, pos: Vector) -> GT:
        if self.axis == 'x':
            return self.grid.get_cell(Vector(self.grid.width - 1 - pos.x, pos.y))
        else:
            return self.grid.get_cell(Vector(pos.x, self.grid.height - 1 - pos.y))


class RotatedGrid(AbsGrid[GT]):
    def __init__(self, grid: AbsGrid[GT], clockwise_angle: Literal[0, 90, 180, 270]):
        self.grid = grid
        self.angle = clockwise_angle

    @property
    def height(self) -> int:
        if self.angle in (0, 180):
            return self.grid.height
        elif self.angle in (90, 270):
            return self.grid.width
        raise RuntimeError(f'invalid rotation angle: {self.angle}')

    @property
    def width(self) -> int:
        if self.angle in (0, 180):
            return self.grid.width
        elif self.angle in (90, 270):
            return self.grid.height
        raise RuntimeError(f'invalid rotation angle: {self.angle}')

    def get_cell(self, pos: Vector) -> GT:
        if self.angle == 0:
            return self.grid.get_cell(pos)
        elif self.angle == 90:
            return self.grid.get_cell(Vector(self.grid.height - 1 - pos.y, pos.x))
        elif self.angle == 180:
            return self.grid.get_cell(Vector(self.grid.width - 1 - pos.x, self.grid.height - 1 - pos.y))
        elif self.angle == 270:
            return self.grid.get_cell(Vector(pos.y, self.grid.width - 1 - pos.x))
        else:
            raise RuntimeError(f'invalid rotation angle: {self.angle}')


class GridSearch:
    def __init__(self, search_char: str, replace_char: str | None, max_count: int | None = None):
        self.search_char = search_char
        self.replace_char = replace_char
        self.max_count = max_count
        self.results: list[Vector] = []

    def search_line(self, line: str, y: int) -> str:
        if self.search_char not in line:
            return line
        ci = line.find(self.search_char, 0)
        while ci != -1:
            if self.max_count is not None and len(self.results) + 1 > self.max_count:
                raise RuntimeError(f'{self.__class__.__name__} found too many occurrences of {self.search_char}')
            self.results.append(Vector(x=ci, y=y))
            if self.replace_char is not None:
                line = line[:ci] + self.replace_char + line[ci + 1:]
            ci = line.find(self.search_char, ci + 1)
        return line

    def single_result(self) -> Vector:
        if len(self.results) == 1:
            return self.results[0]
        raise RuntimeError(f'found an invalid number of "{self.search_char}" ({len(self.results)})')
