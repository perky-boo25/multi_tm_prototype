"""main.py

Runs ANY multitrack machine described in a .txt file.
Give one string per track (tracks you leave out start blank).

    python main.py m2_addition.txt 011 001          track 1 = 011, track 2 = 001
    python main.py m2_addition.txt 011 001 --show   also print every step
    python main.py m2_addition.txt                  asks for the track strings
"""
import sys

from multitrack_tm import MultiTrackTM


def read_arguments():
    args = sys.argv[1:]
    show = False
    if "--show" in args:
        show = True
        args.remove("--show")
    return args, show


def load_machine(path):
    try:
        return MultiTrackTM(path)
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
        accepted = machine.deltaHat(tracks, show)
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