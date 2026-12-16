from collections import defaultdict
from typing import Iterable

from ..common import Day


# noinspection SpellCheckingInspection
WAYPOINT_PATTERN = r'roygbv'
WAYPOINT_INDEXES = dict((w, i) for i, w in enumerate(WAYPOINT_PATTERN))
PAT_SIZE = len(WAYPOINT_PATTERN)


class Day2(Day):
    @staticmethod
    def parse_input(input_str: str) -> Iterable[str]:
        return input_str.strip()

    @staticmethod
    def dist_to_wp_index(cur: int, nxt: int) -> int:
        if nxt == cur:
            return PAT_SIZE
        elif nxt > cur:
            return nxt - cur
        else:
            return (PAT_SIZE - cur) + nxt

    def solve_part1(self, input_str: str) -> str:
        program = self.parse_input(input_str)
        cur_wp_index: int = WAYPOINT_INDEXES['r']
        distance = 0
        for next_wp in program:
            next_index = WAYPOINT_INDEXES[next_wp]
            distance += self.dist_to_wp_index(cur_wp_index, next_index)
            cur_wp_index = next_index
        return str(distance)

    def solve_part2(self, input_str: str) -> str:
        program = self.parse_input(input_str)
        wp_counts = defaultdict(int)
        for wp in program:
            wp_counts[wp] += 1
        cur_wp_index: int = WAYPOINT_INDEXES['r']
        distance = 0
        while len(wp_counts):
            d, wp = max(((self.dist_to_wp_index(cur_wp_index, WAYPOINT_INDEXES[wp]), wp) for wp in wp_counts.keys()))
            distance += d
            wp_count = wp_counts.pop(wp)
            distance += (wp_count - 1) * PAT_SIZE
            cur_wp_index = WAYPOINT_INDEXES[wp]
        return str(distance)


if __name__ == '__main__':
    from ..main import run_puzzle
    run_puzzle(day=2, part=1, s_class=Day2, path_prefix='..', input_file='example_input.txt')
    run_puzzle(day=2, part=2, s_class=Day2, path_prefix='..', input_file='example_input.txt')
