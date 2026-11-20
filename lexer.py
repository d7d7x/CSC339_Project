"""
lexer.py -- Main program

OWNER:     Nawaf
TESTED BY: Abdulrahman (cross-test on Sat Nov 28)
DEADLINE:  Fri Nov 27

Usage:
    python lexer.py tokens.spec input.txt [--dfa]

Tasks (Work_Split.pdf, Section 5):
  - Read both files (clear message if a file is missing)
  - read_spec -> build_dfa -> scan -> print
  - With --dfa also print dump_dfa(dfa)
  - Show RegexError messages nicely
  - On LexError print the tokens found so far, then
    "Lexing Error: unexpected 'c' at Line L, col C" and stop
  - Also Nawaf: Windows executable (PyInstaller) + submission zip + e-mail
"""

import sys

from spec import read_spec           # noqa: F401  (Yaser)
from dfa import build_dfa, dump_dfa  # noqa: F401  (Yaser)
from scanner import scan, LexError   # noqa: F401  (Nawaf)
from regex_parser import RegexError  # noqa: F401  (Abdulrahman)


def main(argv):
    """TODO (Nawaf)."""
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
