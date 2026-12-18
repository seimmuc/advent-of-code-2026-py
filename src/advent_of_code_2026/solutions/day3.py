from itertools import product, permutations
from typing import cast

from advent_of_code_2026.common import Vector, GridSearch
from ..common import Day, line_iterator, Grid


class Day3(Day):
    @staticmethod
    def parse_input(input_str: str) -> Grid[str]:
        tree_map: Grid[str] = Grid()
        for line in line_iterator(input_str):
            if line:
                tree_map.add_line(line)
        return tree_map

    @staticmethod
    def find_all_trees(tree_map: Grid[str]) -> list[Vector]:
        search = GridSearch('#', None)
        for y, line in enumerate(tree_map.lines):
            search.search_line(cast(str, line), y)
        return search.results

    def solve_part1(self, input_str: str) -> str:
        tm = self.parse_input(input_str)
        squares: set[tuple[Vector, Vector]] = set()
        for v1 in self.find_all_trees(tm):
            row_trees = list(x for x in range(v1.x + 1, tm.width) if tm.get_cell(Vector(x, v1.y)) == '#')
            col_trees = list(y for y in range(v1.y + 1, tm.height) if tm.get_cell(Vector(v1.x, y)) == '#')
            for rx, cy in product(row_trees, col_trees):
                if rx - v1.x != cy - v1.y:
                    continue    # ignore non-square rectangles
                v2, v3, v4 = Vector(rx, v1.y), Vector(v1.x, cy), Vector(rx, cy)
                if tm.get_cell(v2) == '#' and tm.get_cell(v3) == '#' and tm.get_cell(v4) == '#':
                    squares.add((v1, v4))
        return str(len(squares))

    def solve_part2(self, input_str: str) -> str:
        tm = self.parse_input(input_str)
        trees = self.find_all_trees(tm)
        squares: set[tuple[Vector, Vector]] = set() # set of (t1, t2) tuples
        for t1, t2 in permutations(trees, 2):
            if not (t2.x > t1.x and t2.y >= t1.y):
                continue    # t2 must be in the south-east quadrant from t1, or directly east
            delta_rotated: Vector = (t2 - t1).rotate(1)
            # t1 and t2 are known to be trees, find t3 and t4 locations and check validity and if there are trees there
            if all(tm.is_in_bounds(v) and tm.get_cell(v) == '#' for v in (t1 + delta_rotated, t2 + delta_rotated)):
                squares.add((t1, t2))
        return str(len(squares))


if __name__ == '__main__':
    from ..main import run_puzzle
    run_puzzle(day=3, part=1, s_class=Day3, path_prefix='..', input_file='example_input.txt')
    run_puzzle(day=3, part=2, s_class=Day3, path_prefix='..', input_file='example_input.txt')
