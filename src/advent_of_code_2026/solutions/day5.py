import re
from collections import deque
from enum import Enum, auto
from typing import Iterable, cast

from ..common import Day, line_iterator


class Day5Action(Enum):
    DGT = auto(),   # [A]
    MULT = auto(),  # [*A]
    DIV = auto(),   # [/A]
    REPL = auto(),  # [A->B]
    OCT = auto(),   # [oct]
    BKSP = auto(),  # [bksp]


action_regex: Iterable[tuple[re.Pattern[str], Day5Action]] = (
    (re.compile(r'\[(\d)]'), Day5Action.DGT),
    (re.compile(r'\[\*(\d+)]'), Day5Action.MULT),
    (re.compile(r'\[/(\d+)]'), Day5Action.DIV),
    (re.compile(r'\[(\d)->(\d)]'), Day5Action.REPL),
    (re.compile(r'\[oct]'), Day5Action.OCT),
    (re.compile(r'\[bksp]'), Day5Action.BKSP),
)


class Day5Button:
    def __init__(self, act: Day5Action, a: int | None = None, b: int | None = None):
        self.act = act
        self.a = a
        self.b = b

class Day5MicrowaveState:
    __slots__ = ['num', 'stp']
    def __init__(self, num: int, stp: int):
        self.num = num
        self.stp = stp


class Day5(Day):
    @staticmethod
    def parse_input(input_str: str) -> list[Day5Button]:
        buttons_txt: list[str] = next(line_iterator(input_str)).strip().split(' ')
        buttons: list[Day5Button] = []
        for bt in buttons_txt:
            btn: Day5Button | None = None
            for ar, at in action_regex:
                match = ar.fullmatch(bt)
                if match is None:
                    continue
                g = match.groups()
                a = None if len(g) < 1 else int(g[0])
                b = None if len(g) < 2 else int(g[1])
                btn = Day5Button(at, a, b)
                break
            if btn is None:
                raise RuntimeError(f'Invalid input: "{bt}" is not a valid button')
            buttons.append(btn)
        return buttons

    @staticmethod
    def press(num: int, button: Day5Button) -> int:
        match button.act:
            case Day5Action.DGT:
                # Assumes button.a is 1 decimal digit
                return num * 10 + cast(int, button.a)
            case Day5Action.MULT:
                return num * cast(int, button.a)
            case Day5Action.DIV:
                return num // cast(int, button.a)
            case Day5Action.REPL:
                # Assumes button.a and button.b are both 1 decimal digit each
                # Apparently string conversion is generally faster than pure python math; this of course differs based
                # on the language and runtime
                return int(str(num).replace(str(button.a), str(button.b)))
            case Day5Action.OCT:
                return int(f'{num:o}')
            case Day5Action.BKSP:
                return num // 10

    def solve_part1(self, input_str: str) -> str:
        buttons = self.parse_input(input_str)
        reachable: set[int] = {0}
        states: deque[Day5MicrowaveState] = deque([Day5MicrowaveState(0, 0)])
        while states:
            state = states.pop()
            for btn in buttons:
                new_num = self.press(state.num, btn)
                reachable.add(new_num)
                if state.stp + 1 < 3:
                    states.append(Day5MicrowaveState(new_num, state.stp + 1))
        return str(sum(reachable))

    def solve_part2(self, input_str: str) -> str:
        buttons = self.parse_input(input_str)
        reachable: set[int] = {0}
        states: deque[int] = deque([0])
        while states:
            num = states.pop()
            for btn in buttons:
                new_num = self.press(num, btn)
                if new_num > 9999 or new_num in reachable:
                    continue
                reachable.add(new_num)
                states.append(new_num)
        return str(sum(reachable))


if __name__ == '__main__':
    from ..main import run_puzzle
    run_puzzle(day=5, part=1, s_class=Day5, path_prefix='..', input_file='example_input.txt')
    run_puzzle(day=5, part=2, s_class=Day5, path_prefix='..', input_file='example_input.txt')
