

import argparse
import sys
from pathlib import Path
from typing import Sequence

from scanner import LexError, print_tokens, scan


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the team's regex-driven lexer, or test Nawaf's scanner.",
        usage="%(prog)s tokens.spec input.txt [--dfa]\n"
              "       %(prog)s --demo input.txt [--dfa]",
    )
    parser.add_argument("paths", nargs="*", metavar="FILE")
    parser.add_argument("--dfa", action="store_true", help="also display the DFA")
    parser.add_argument("--demo", action="store_true", help="use the handmade test DFA")
    args = parser.parse_args(argv)
    required_paths = 1 if args.demo else 2
    if len(args.paths) != required_paths:
        parser.error("provide one input file with --demo, or a spec file and an input file")

    input_path = Path(args.paths[-1])
    try:
        text = input_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"Input file error: {input_path}: {error}", file=sys.stderr)
        return 1

    if args.demo:
        from demo_dfa import build_demo_dfa, dump_demo_dfa
        dfa = build_demo_dfa()
        dump = dump_demo_dfa
    else:
        spec_path = Path(args.paths[0])
        if not spec_path.is_file():
            print(f"Token specification file not found: {spec_path}", file=sys.stderr)
            return 1
        try:
            from spec import read_spec
            from dfa import build_dfa, dump_dfa
            from regex_parser import RegexError
        except ImportError as error:
            print(
                f"Project modules are not ready: {error}. Add the team's spec.py, "
                "dfa.py, regex_parser.py and thompson.py beside lexer.py. "
                "Use --demo to test your scanner now.",
                file=sys.stderr,
            )
            return 1
        try:
            stage = "read_spec"
            specs = read_spec(str(spec_path))
            stage = "build_dfa"
            dfa = build_dfa(specs)
        except NotImplementedError:
            print(
                f"Team stage not ready: {stage}() is not implemented yet. "
                "Use --demo to test your scanner now.",
                file=sys.stderr,
            )
            return 1
        except RegexError as error:
            print(f"Regex Error: {error}", file=sys.stderr)
            return 1
        except (OSError, UnicodeError) as error:
            print(f"Token specification file error: {error}", file=sys.stderr)
            return 1
        dump = dump_dfa

    if args.dfa:
        try:
            description = dump(dfa)
        except NotImplementedError:
            print("Team stage not ready: dump_dfa() is not implemented yet.", file=sys.stderr)
            return 1
        print(description)
        print()

    try:
        tokens = scan(dfa, text)
    except LexError as error:
        print_tokens(error.tokens)
        print(f"Lexing Error: {error}")
        return 1
    except ValueError as error:
        print(f"DFA Error: {error}", file=sys.stderr)
        return 1

    print_tokens(tokens)
    print("Lexing Completed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
