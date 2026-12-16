# multitrack_tm.py
#
# Three classes: State, Tape and MultiTrackTM.
# Nothing here is specific to one problem. The states and rules are set up
# outside these classes (see main.py).
# The machine only looks up a rule, writes, moves, and changes state.

from copy import deepcopy

MOVES = ["R", "SR", "L", "SL", "S"]


# =====================================================================
class State:
    # One state and its row of the transition table.

    def __init__(self, name):
        self.name = name
        self.next = {}

    def setNext(self, read, next_state, write, move):
        
        # Add ONE rule: reading these symbols -> go to next_state, write, move.
        read = tuple(read)
        write = tuple(write)
        if move not in MOVES:
            raise ValueError("Bad move: " + move)
        if read in self.next:
            raise ValueError("Two rules for " + str(read) + " in state " + self.name)
        self.next[read] = (next_state, write, move)

    def delta(self, read):
        
        # Return (next_state, write, move), or None if there is no rule.
        return self.next.get(tuple(read))


# =====================================================================
class Tape:
    # A list of cells. Each cell is a tuple with one symbol per track.

    def __init__(self, num_tracks, blank):
        self.num_tracks = num_tracks
        self.blank = blank
        self.cells = []
        self.head = 0

    def load(self, columns, head):
        self.cells = list(columns)
        self.head = head

    def read(self):
        return self.cells[self.head]

    def write(self, symbols):
        self.cells[self.head] = tuple(symbols)

    def move(self, move):
        if move in ["R", "SR"]:
            self.head += 1
        if move in ["L", "SL"]:
            self.head -= 1
        self.grow()

    def grow(self):
        # If the head went past an end, add a blank cell there.
        blank_cell = (self.blank,) * self.num_tracks
        if self.head < 0:
            self.cells.insert(0, blank_cell)
            self.head = 0
        if self.head >= len(self.cells):
            self.cells.append(blank_cell)

    def __str__(self):
        lines = []
        for index in range(self.num_tracks):
            row = ""
            for cell in self.cells:
                row += cell[index] + "  "
            lines.append("  Track " + str(index + 1) + ":  " + row)
        lines.append(" " * (12 + 3 * self.head) + "^")
        return "\n".join(lines)


# =====================================================================
class MultiTrackTM:
    def __init__(self, q, f, sigma, tape_symbols, num_tracks, start,
                 blank="B", left_end=None, right_end=None):
        # q: list of State, f: final state names, sigma: input symbols
        self.q = deepcopy(q)
        self.f = list(f)
        self.sigma = list(sigma)
        self.tape_symbols = list(tape_symbols)
        self.num_tracks = num_tracks
        self.blank = blank
        self.left_end = left_end
        self.right_end = right_end
        self.start = self.get_state(start)
        self.tapeHead = self.start
        self.tape = Tape(num_tracks, blank)
        self.steps = 0
        self.last_move = None
        self.check()

    def get_state(self, name):
        for state in self.q:
            if state.name == name:
                return state
        raise ValueError("Unknown state: " + name)

    # ------------------------------------------------------------------
    # Checking the machine definition
    # ------------------------------------------------------------------
    def check(self):
        for name in self.f:
            self.get_state(name)
        self.check_end_cell(self.left_end)
        self.check_end_cell(self.right_end)
        for state in self.q:
            self.check_state(state)

    def check_end_cell(self, cell):
        if cell is None:
            return
        if len(cell) != self.num_tracks:
            raise ValueError("End cell " + str(cell) + " needs one symbol per track")

    def check_state(self, state):
        for read, rule in state.next.items():
            write = rule[1]
            self.check_rule(state, read, write)

    def check_rule(self, state, read, write):
        if len(read) != self.num_tracks:
            raise ValueError("State " + state.name + ": " + str(read) + " needs one symbol per track")
        if len(write) != self.num_tracks:
            raise ValueError("State " + state.name + ": " + str(write) + " needs one symbol per track")
        for symbol in read + write:
            if symbol not in self.tape_symbols:
                raise ValueError("State " + state.name + ": " + symbol + " is not a tape symbol")

    # ------------------------------------------------------------------
    # Input string(s) -> tape
    # ------------------------------------------------------------------
    def check_input(self, tracks):
        if len(tracks) > self.num_tracks:
            raise ValueError("Too many tracks: the machine has " + str(self.num_tracks))
        text = "".join(tracks)
        if text == "":
            raise ValueError("Input is empty")
        for symbol in text:
            if symbol not in self.sigma:
                raise ValueError("Symbol " + symbol + " is not in the input alphabet")

    def make_columns(self, tracks):
        # ['011', '001'] -> [('0','0','B'), ('1','0','B'), ('1','1','B')]
        tracks = list(tracks)
        while len(tracks) < self.num_tracks:
            tracks.append("")
        length = max(len(track) for track in tracks)
        padded = []
        for track in tracks:
            padded.append(track.ljust(length, self.blank))
        columns = []
        for i in range(length):
            column = []
            for track in padded:
                column.append(track[i])
            columns.append(tuple(column))
        return columns

    def load_input(self, tracks):
        # Tape = [padding/left end] + input columns + [padding/right end]. Head on first input column.
        self.check_input(tracks)
        columns = self.make_columns(tracks)
        if self.left_end is None and self.right_end is None:
            pad = [(self.blank,) * self.num_tracks] * 2
            columns = pad + columns + pad
            head = 2
        else:
            head = 0
            if self.left_end is not None:
                columns.insert(0, self.left_end)
                head = 1
            if self.right_end is not None:
                columns.append(self.right_end)
        self.tape.load(columns, head)

    # ------------------------------------------------------------------
    # Running the machine
    # ------------------------------------------------------------------
    def step(self):
        # Do ONE move. Return False when there is no rule (the machine halts).
        read = self.tape.read()
        rule = self.tapeHead.delta(read)
        if rule is None:
            return False
        next_state, write, move = rule
        self.last_move = (self.tapeHead.name, read, write, move, next_state.name)
        self.tape.write(write)
        self.tape.move(move)
        self.tapeHead = next_state
        return True

    def deltaHat(self, string, show=False, max_steps=100000):
        # Run on the input, with tracks separated by spaces, e.g. "011 001".
        # Return True if the machine halts in a final state.
        self.load_input(string.split())
        self.tapeHead = self.start
        self.steps = 0
        self.last_move = None
        if show:
            self.show("Start")
        while self.steps < max_steps:
            moved = self.step()
            if not moved:
                break
            self.steps += 1
            if show:
                old, read, write, move, new = self.last_move
                print(f"Step {self.steps}: δ({old}, {list(read)}) = ({new}, {list(write)}, {move})")
                print(self.tape)
                print()
        if self.steps == max_steps and self.tapeHead.delta(self.tape.read()) is not None:
            raise ValueError("Did not halt within " + str(max_steps) + " steps")
        if show:
            print("Halted in " + self.tapeHead.name + " after " + str(self.steps) + " steps.")
        return self.tapeHead.name in self.f

    def show(self, title):
        print(title + ": state = " + self.tapeHead.name)
        print(self.tape)
        print()

    # ------------------------------------------------------------------
    # Result
    # ------------------------------------------------------------------
    def get_tracks(self):
        # Final content of each track as a string (end cells and outer blanks removed).
        cells = list(self.tape.cells)
        if self.left_end in cells:
            cells.remove(self.left_end)
        if self.right_end in cells:
            cells.reverse()
            cells.remove(self.right_end)
            cells.reverse()
        tracks = []
        for index in range(self.num_tracks):
            text = ""
            for cell in cells:
                text += cell[index]
            tracks.append(text.strip(self.blank))
        return tracks