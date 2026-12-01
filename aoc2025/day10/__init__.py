"""Day 10 solution."""

from collections.abc import Container, Sized
from typing import Deque, Dict, Container as ContainerType, Hashable, Iterable, List, Set, Tuple
from collections import deque
from aoc2026.common import read_input, read_input_lines

class IndicatorOperand:
    def __init__(self, data: str) -> None:
        ones = list(map(int,data[1:-1].split(",")))
        str_repr: str = "0" * max(ones)
        for loc in ones:
            str_repr = str_repr[:loc] + "1" + str_repr[loc+1:]
        self.value = int(str_repr[::-1], 2)

class IndicatorState:
    def __init__(self, id, distance):
        self.id = id
        self.distance = distance
        # From, Operand Value
        self.inbound_transitions: Dict[int, int] = {}
        # Operand Value, To
        self.outbound_transitions: Dict[int, int] = {}

class Indicators:
    def __init__(self, data: str) -> None:
        components = data.split(" ")
        self.indicator_bits = len(components[0]) - 2
        self.indicator_target = int( components[0][1:-1].replace(".","0").replace("#","1")[::-1], 2)
        self.operands = list(map(IndicatorOperand, components[1:-1]))
        self.states = {
            0: IndicatorState(0, 0)
        }

        # From, Operand Value
        to_process: Deque[Tuple[int, int]] = deque()
        for operand in self.operands:
            to_process.append((0, operand.value))
        
        while len(to_process) > 0:
            from_state, operand = to_process.popleft()
            from_state_obj = self.states[from_state]
            if operand not in from_state_obj.outbound_transitions:
                to_state = from_state ^ operand
                from_state_obj.outbound_transitions[operand] = to_state
                new_distance = from_state_obj.distance + 1
                
                to_state_obj = self.states.setdefault(
                    to_state, 
                    IndicatorState(to_state, new_distance)
                )
                to_state_obj.inbound_transitions[from_state] = operand
                if to_state_obj.distance > new_distance:
                    to_state_obj.distance = new_distance
                
                to_state_transitions = to_state_obj.outbound_transitions
                for new_operand in self.operands:
                    if new_operand.value not in to_state_transitions:
                        to_process.append((to_state, new_operand.value))
        
        self.distance = self.states[self.indicator_target].distance

class Matrix(Container, Sized):
    def __init__(self) -> None:
        self._data: List[Tuple[float, ...]] = []

    def __contains__(self, x: object) -> bool:
        return x in self._data
    
    def __len__(self) -> int:
        return len(self._data)
    
    def add_row(self, row: Tuple[float, ...]) -> None:
        self._data.append(row)

    def replace_row(self, index: int, row: Tuple[float, ...]) -> None:
        self._data[index] = row

    def sort_by_columns(self, columns: ContainerType[int], descending: bool = True, start_row: int = 0) -> None:
        print("Sort by ", columns, "@", start_row)
        print(self)
        print("Top", self._data[0:start_row])
        print("Bottom Pre-Normalise", self._data[start_row:])
        for ix, row in enumerate(self._data):
            if ix >= start_row and row[start_row] < 0:
                print(row, 'Normalise to', end='\t')
                self._data[ix] = tuple(map(lambda n: n * -1, row))
                print(self._data[ix])
            print(tuple(v for ix, v in enumerate(row) if ix in columns))
        self._data = self._data[0:start_row] + sorted(self._data[start_row:], key = lambda row: tuple(v for ix, v in enumerate(row) if ix in columns), reverse=descending)
        print("Bottom Post-Normalise", self._data[start_row:])
        print(self)

    def row(self, index: int) -> Tuple[float, ...]:
        return self._data[index]

    def cell(self, row: int, col: int) -> float:
        return self._data[row][col]

    def __repr__(self) -> str:
        return "\n".join(map(str,self._data)) + "\n\n" 

class Joltages:
    def __init__(self, data: str) -> None:
        components = data.split(" ")
        self.targets = tuple(map(int, components[-1][1:-1].split(",")))
        self.buttons = { d[0]: d[1] for d in map(lambda d: (d[0], tuple(map(int, d[1][1:-1].split(",")))), enumerate(components[1:-1])) }
        #print(self.targets)
        print(self.buttons)
        matrix: Matrix = Matrix()
        for ix, v in enumerate(self.targets):
            equation = (len(self.buttons) * [0]) + [v] 
            for bk in [bk for bk, bv in self.buttons.items() if ix in bv]:
                equation[bk] = 1
            equation = tuple(equation)
            if equation not in matrix:
                matrix.add_row(equation)
        if len(matrix) < (len(self.buttons) - 1):
            matrix.add_row(tuple([0] * (len(self.buttons) + 1)))
        for i in range(0, len(matrix)):
            matrix.sort_by_columns(range(0, i + 2), start_row = i)
            pivot = matrix.row(i)
            print("Pivot", pivot)
            for j in range(i + 1, len(matrix)):
                if matrix.cell(j, i) != 0:
                    pivot_multiplier = 0 - pivot[i]
                    print(matrix.row(j), '\t + \t ', pivot_multiplier, '\t x \t', pivot, end='\t')
                    matrix.replace_row(j, tuple(map(lambda n: matrix.cell(j, n[0]) + (pivot_multiplier * n[1]), enumerate(pivot))))
                    print(' = \t', matrix.row(j))

        print(matrix)
        for i in reversed(range(1, len(matrix))):
            if matrix.cell(i, i) == 1:
                pivot = matrix.row(i)
                print("Reverse Pivot", pivot)
                for j in range(0, i):
                    if matrix.cell(j, i) != 0:
                        pivot_multiplier = 0 - (matrix.cell(j, i) // pivot[i])
                        print(matrix.row(j), '\t + \t ', pivot_multiplier, '\t x \t', pivot, end='\t')
                        matrix.replace_row(j, tuple(map(lambda n: matrix.cell(j, n[0]) + (pivot_multiplier * n[1]), enumerate(pivot))))
                        print(' = \t', matrix.row(j))
        print(matrix)
        input()


def part_one():
    """Solve part one."""
    data = read_input_lines(10, 1)
    if data is None:
        return None
    return sum(map(lambda m: m.distance, map(Indicators, data)))


def part_two():
    """Solve part two."""
    data = read_input_lines(10, 2)
    if data is None:
        return None
    return sum(map(lambda m: m.distance, list(map(Joltages, data))))
