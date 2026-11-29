# lexer.py - main program
# usage: python lexer.py tokens.spec input.txt [--dfa]
# reads the spec, builds the DFA, scans the input and prints the tokens

import argparse
import os
import sys

from spec import read_spec
from dfa import build_dfa, dump_dfa
from regex_parser import RegexError
from scanner import LexError, print_tokens, scan


def main():
    parser = argparse.ArgumentParser(
        description="Regex driven lexer (regex -> NFA -> DFA -> scanner).",
        usage="%(prog)s tokens.spec input.txt [--dfa]",
    )
    parser.add_argument("paths", nargs="*", metavar="FILE")
    parser.add_argument("--dfa", action="store_true", help="also print the DFA")
    args = parser.parse_args()
    if len(args.paths) != 2:
        parser.error("give a spec file and an input file")
    spec_path, input_path = args.paths

    try:
        with open(input_path, encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeError) as error:
        print(f"Input file error: {input_path}: {error}", file=sys.stderr)
        return 1

    if not os.path.isfile(spec_path):
        print(f"Token specification file not found: {spec_path}", file=sys.stderr)
        return 1

    try:
        specs = read_spec(spec_path)
        dfa = build_dfa(specs)
    except RegexError as error:
        print(f"Regex Error: {error}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as error:
        print(f"Token specification file error: {error}", file=sys.stderr)
        return 1

    if args.dfa:
        print(dump_dfa(dfa))
        print()

    try:
        tokens = scan(dfa, text)
    except LexError as error:
        # print what was found before the bad char, then the error
        print_tokens(error.tokens)
        print(f"Lexing Error: {error}")
        return 1

    print_tokens(tokens)
    print("Lexing Completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
