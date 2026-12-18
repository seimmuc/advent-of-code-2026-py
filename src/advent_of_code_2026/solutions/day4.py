from itertools import count, batched

from ..common import Day, line_iterator


class Day4(Day):
    @staticmethod
    def parse_input_part1(input_str: str) -> list[str]:
        return list(l for l in line_iterator(input_str) if l)

    @staticmethod
    def parse_input_part2(input_str: str) -> str:
        return ''.join(l.strip() for l in line_iterator(input_str))

    @staticmethod
    def build_instructions(code: str, n: int) -> list[str] | None:
        instructions: list[str] = ['?'] * n
        batches: list[tuple[str, ...]] = list(batched(code, n))
        for i in range(n):
            for b in batches:
                if i >= len(b) or b[i] == '?' or b[i] == instructions[i]:
                    continue
                if instructions[i] == '?':
                    instructions[i] = b[i]
                else:
                    # Cannot build instructions with the length of n
                    return None
        return instructions

    def solve_part1(self, input_str: str) -> str:
        codes = self.parse_input_part1(input_str)
        total_instructions = 0
        for code in codes:
            for n in count(1):
                instructions = self.build_instructions(code, n)
                if instructions is not None:
                    total_instructions += len(instructions)
                    break
        return str(total_instructions)

    def solve_part2(self, input_str: str) -> str:
        code = self.parse_input_part2(input_str)
        result = 0
        for n in count(1):
            instructions = self.build_instructions(code, n)
            if instructions is not None:
                result = len(instructions)
                break
        return str(result)


if __name__ == '__main__':
    from ..main import run_puzzle
    run_puzzle(day=4, part=1, s_class=Day4, path_prefix='..', input_file='example_input.txt')
    run_puzzle(day=4, part=2, s_class=Day4, path_prefix='..', input_file='example_input.txt')
