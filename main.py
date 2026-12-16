"""main.py

Runs ANY multitrack machine described in a .txt file.
Give one string per track (tracks you leave out start blank).

    python main.py test.txt 011 001          track 1 = 011, track 2 = 001
    python main.py test.txt 011 001 --show   also print every step
    python main.py test.txt                  asks for the track strings
"""
import sys

from multitrack_tm import MultiTrackTM, State

REQUIRED = ["states", "input symbols", "tape symbols", "blank", "tracks",
            "start state", "final states"]


def split_symbols(text):
    # '0, 1, +'  ->  ['0', '1', '+']
    symbols = []
    for part in text.split(","):
        symbols.append(part.strip())
    return symbols


def read_arguments():
    args = sys.argv[1:]
    show = False
    if "--show" in args:
        show = True
        args.remove("--show")
    return args, show


def read_file(path):
    # Split the file into settings (key: value) and rule lines.
    settings = {}
    rules = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line == "" or line.startswith("#"):
                continue
            if line.startswith("δ("):
                rules.append(line)
            elif ":" in line:
                key, value = line.split(":", 1)
                settings[key.strip().lower()] = value.strip()
            else:
                raise ValueError("Cannot understand line: " + line)
    for key in REQUIRED:
        if key not in settings:
            raise ValueError("The file is missing: " + key)
    return settings, rules


def split_rule(line):
    short = line.replace(" ", "")
    try:
        left, right = short.split("])=(")
        state_name, read = left[2:].split(",[")
        next_name, rest = right.split(",[")
        write, move = rest.split("],")
    except ValueError:
        raise ValueError("Cannot read this rule: " + line)
    move = move.replace(")", "")
    return state_name, read, next_name, write, move


def add_rule(states, line):
    # 'δ(q0, [0,0,B]) = (q1, [0,0,B], SR)' becomes one entry in q0's row.
    state_name, read, next_name, write, move = split_rule(line)
    for name in [state_name, next_name]:
        if name not in states:
            raise ValueError("Unknown state: " + name)
    states[state_name].setNext(split_symbols(read), states[next_name],
                               split_symbols(write), move)


def optional_cell(settings, key):
    if key not in settings:
        return None
    return tuple(split_symbols(settings[key]))


def build_machine(path):
    settings, rules = read_file(path)
    states = {}
    for name in split_symbols(settings["states"]):
        states[name] = State(name)
    for line in rules:
        add_rule(states, line)
    return MultiTrackTM(list(states.values()),
                        split_symbols(settings["final states"]),
                        split_symbols(settings["input symbols"]),
                        split_symbols(settings["tape symbols"]),
                        int(settings["tracks"]),
                        settings["start state"],
                        settings["blank"],
                        optional_cell(settings, "left end"),
                        optional_cell(settings, "right end"))


def load_machine(path):
    try:
        return build_machine(path)
    except (OSError, ValueError) as error:
        print("Cannot load machine: " + str(error))
        return None


def ask_for_tracks(machine):
    prompt = "Input strings for " + str(machine.num_tracks) + " tracks, separated by spaces: "
    text = input(prompt)
    return text.split()


def print_tracks(machine):
    tracks = machine.get_tracks()
    for index in range(len(tracks)):
        print("Track " + str(index + 1) + ": " + tracks[index])


def run_machine(machine, tracks, show):
    try:
        accepted = machine.deltaHat(" ".join(tracks), show)
    except ValueError as error:
        print("REJECTED: " + str(error))
        return 1
    if accepted:
        print("ACCEPTED")
    else:
        print("REJECTED")
    print_tracks(machine)
    if accepted:
        return 0
    return 1


def main():
    args, show = read_arguments()
    if len(args) == 0:
        print("Usage: python main.py machine.txt track1 track2 ... [--show]")
        return 2
    machine = load_machine(args[0])
    if machine is None:
        return 2
    tracks = args[1:]
    if len(tracks) == 0:
        tracks = ask_for_tracks(machine)
    return run_machine(machine, tracks, show)


if __name__ == "__main__":
    sys.exit(main())