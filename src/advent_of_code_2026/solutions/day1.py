from collections import defaultdict

from ..common import Day, line_iterator


class Day1(Day):
    @staticmethod
    def parse_input(input_str: str) -> list[int]:
        return list(int(line) for line in line_iterator(input_str))

    @staticmethod
    def to_sorted_list_by_count(ids: list[int]) -> list[tuple[int, int]]:
        id_counts: dict[int, int] = defaultdict(int)
        for item_id in ids:
            id_counts[item_id] += 1
        return list(sorted((c, i) for i, c in id_counts.items()))

    def solve_part1(self, input_str: str) -> str:
        ids: list[int] = self.parse_input(input_str)
        inverted_counts_list = self.to_sorted_list_by_count(ids)
        gizmos_id, contraptions_id, apparatuses_id = tuple(inverted_counts_list.pop()[1] for _ in range(3))
        return str(gizmos_id * contraptions_id * apparatuses_id)

    def solve_part2(self, input_str: str) -> str:
        ids: list[int] = self.parse_input(input_str)
        inverted_counts_list = self.to_sorted_list_by_count(ids)
        inverted_counts_list.reverse()
        thingamabobs_id, thingamajigs_id, screws_id = tuple(inverted_counts_list.pop()[1] for _ in range(3))
        return str(thingamabobs_id * thingamajigs_id * screws_id)


if __name__ == '__main__':
    from ..main import run_puzzle
    run_puzzle(day=1, part=1, s_class=Day1, path_prefix='..', input_file='example_input.txt')
    run_puzzle(day=1, part=2, s_class=Day1, path_prefix='..', input_file='example_input.txt')
