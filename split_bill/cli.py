"""Command-line entry point."""

import sys

from split_bill.core import format_euros, parse_amount, parse_person, split_weighted

USAGE = "Uso: python -m split_bill IMPORTE PERSONA[:PESO] [PERSONA[:PESO] ...]"


def main(argv=None):
    """Run the app with argv (arguments without the program name). Return the exit code."""
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) < 2:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        total = parse_amount(argv[0])
        people = [parse_person(text) for text in argv[1:]]
        shares = split_weighted(total, people)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    for person, cents in shares.items():
        print(f"{person}: {format_euros(cents)}")
    return 0
